"""Các phép phân tích cho ứng dụng web: chất lượng ảnh, vùng tổn thương, độ ổn định và vùng ảnh hưởng."""
import cv2
import numpy as np
import torch

from data import EVAL_TF, SIZE

WHITE_BORDER = 0.6      # từ mức này coi như ảnh có nền trắng (chỉ 18/2.516 ảnh huấn luyện, nhưng 70/80 ảnh nền trắng của UCI)
BLUR, DARK, BRIGHT, SMALL = 25, 100, 245, SIZE


def shrink(img, side=800):
    k = min(1, side / max(img.shape[:2]))
    return cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else img


def quality(img):
    """img: BGR. Độ nét là phương sai Laplacian, độ sáng là trung bình kênh V, viền trắng là tỷ lệ 4% mép ảnh màu trắng."""
    s = shrink(img)
    hsv = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)
    b = max(2, int(min(s.shape[:2]) * 0.04))
    edge = np.ones(s.shape[:2], bool)
    edge[b:-b, b:-b] = False
    white = (hsv[..., 1] < 60) & (hsv[..., 2] > 120)
    return dict(width=img.shape[1], height=img.shape[0],
                sharpness=float(cv2.Laplacian(cv2.cvtColor(s, cv2.COLOR_BGR2GRAY), cv2.CV_64F).var()),
                brightness=float(hsv[..., 2].mean()), white_border=float(white[edge].mean()))


def _largest(mask, center=False):
    """Vùng liền lớn nhất; center=True ưu tiên vùng gần tâm ảnh."""
    n, lab, stats, cen = cv2.connectedComponentsWithStats(mask)
    if n < 2:
        return np.zeros_like(mask)
    score = stats[1:, 4].astype(float)
    if center:
        h, w = mask.shape
        score *= np.exp(-(((cen[1:] - (w / 2, h / 2)) / (w, h)) ** 2).sum(1) / 0.15)
    return (lab == 1 + score.argmax()).astype(np.uint8)


def _fill(mask):
    cs, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    return cv2.drawContours(np.zeros_like(mask), cs, -1, 1, -1)


def leaf_mask(s, white):
    """Tách phiến lá. Nền trắng: ngưỡng độ bão hòa. Ngoài đồng: GrabCut, khởi tạo từ vùng ngả vàng/nâu lớn gần tâm."""
    if white:
        S = cv2.cvtColor(s, cv2.COLOR_BGR2HSV)[..., 1]
        m = cv2.morphologyEx((S > 60).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        return _fill(_largest(m))
    a = cv2.cvtColor(cv2.GaussianBlur(s, (5, 5), 0), cv2.COLOR_BGR2LAB)
    seed = ((a[..., 1] > 121) & (a[..., 0] > 90)).astype(np.uint8)
    seed = cv2.morphologyEx(seed, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    seed = _largest(cv2.morphologyEx(seed, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8)), center=True)
    if seed.mean() < 0.01:
        return seed * 0
    r = max(9, int(min(s.shape[:2]) * 0.06)) | 1
    near = cv2.dilate(seed, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)))
    gc = np.full(seed.shape, cv2.GC_BGD, np.uint8)
    gc[near > 0] = cv2.GC_PR_BGD
    gc[seed > 0] = cv2.GC_PR_FGD
    gc[cv2.erode(seed, np.ones((5, 5), np.uint8)) > 0] = cv2.GC_FGD
    cv2.setRNGSeed(0)
    cv2.grabCut(s, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
    m = np.isin(gc, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8)
    return _fill(_largest(cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))))


def crop_leaf(img, polygon, aspect=0.5, pad=0.08):
    """Cắt hộp bao vùng khoanh, chừa thêm nền để cạnh ngắn ít nhất bằng aspect lần cạnh dài.

    Cắt quá sát một lá dài sẽ bị bóp méo khi đưa về ảnh vuông 224x224.
    """
    H, W = img.shape[:2]
    p = np.array(polygon) * (W, H)
    (x0, y0), (x1, y1) = p.min(0), p.max(0)
    w, h = (x1 - x0) * (1 + 2 * pad), (y1 - y0) * (1 + 2 * pad)
    w, h = max(w, h * aspect), max(h, w * aspect)
    w, h = int(min(max(w, 2), W)), int(min(max(h, 2), H))
    x, y = int(np.clip((x0 + x1 - w) / 2, 0, W - w)), int(np.clip((y0 + y1 - h) / 2, 0, H - h))
    return img[y:y + h, x:x + w]


def segment(img, sensitivity=0, polygon=None):
    """Phân vùng phiến lá theo màu: còn xanh, vàng úa, hoại tử (nâu hoặc xám trắng).

    polygon: các điểm (x, y) trong khoảng 0..1 do người dùng khoanh quanh lá; bỏ trống thì tự tách lá.
    sensitivity từ -10 đến 10: càng cao thì càng nhiều điểm bị tính là tổn thương. Trả về dict hoặc None nếu
    không tách được lá. Đây là ước tính theo ngưỡng màu, không phải mô hình học từ nhãn vẽ tay.
    """
    s = shrink(img, 640)
    white = quality(img)["white_border"] >= WHITE_BORDER
    if polygon:
        pts = (np.array(polygon) * (s.shape[1] - 1, s.shape[0] - 1)).round().astype(np.int32)
        leaf = cv2.fillPoly(np.zeros(s.shape[:2], np.uint8), [pts], 1)
        if white:                                   # nền trắng nằm trong vùng khoanh không phải là lá
            leaf &= leaf_mask(s, True)
    else:
        leaf = leaf_mask(s, white)
    if leaf.mean() < 0.01:
        return None
    inner = cv2.erode(leaf, np.ones((3, 3), np.uint8)) > 0
    b = cv2.GaussianBlur(s, (3, 3), 0)
    A, S = cv2.cvtColor(b, cv2.COLOR_BGR2LAB)[..., 1].astype(int), cv2.cvtColor(b, cv2.COLOR_BGR2HSV)[..., 1]
    dead = inner & ((A > 136 - sensitivity) | ((S < 65 + 2 * sensitivity) & (A > 118)))
    dead = cv2.morphologyEx(dead.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)) > 0
    yellow = inner & ~dead & (A > 121 - sensitivity)
    rgb = cv2.cvtColor(s, cv2.COLOR_BGR2RGB)
    out = (rgb * np.where(leaf[..., None] > 0, 1, 0.35)).astype(np.uint8)
    for m, c in ((yellow, (255, 200, 0)), (dead, (220, 30, 60))):
        out[m] = (0.45 * rgb[m] + 0.55 * np.array(c)).astype(np.uint8)
    cs, _ = cv2.findContours(leaf, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(out, cs, -1, (40, 110, 255), 2)
    n, _, st, _ = cv2.connectedComponentsWithStats(dead.astype(np.uint8))
    area = max(1, inner.sum())
    return dict(image=out, leaf=float(leaf.mean()), reliable=bool(polygon) or white, dead=float(dead.sum() / area), yellow=float(yellow.sum() / area),
                spots=int((st[1:, 4] >= 12).sum()))


@torch.no_grad()
def probs(model, images, batch=16):
    x = torch.stack([EVAL_TF(i) for i in images])
    return torch.cat([model(b).softmax(1) for b in x.split(batch)]).numpy()


def flips(x):
    """Ảnh gốc và 3 bản lật (ngang, dọc, cả hai): bệnh không đổi nên dự đoán cũng không nên đổi."""
    return [x, x[:, ::-1].copy(), x[::-1].copy(), x[::-1, ::-1].copy()]


def entropy(p):
    """Entropy chuẩn hóa: 0 là chắc chắn, 1 là các lớp ngang nhau."""
    p = np.clip(p, 1e-9, 1)
    return float(-(p * np.log(p)).sum() / np.log(len(p)))


def occlusion(model, x, k, grid=7):
    """Che lần lượt từng ô rồi đo mức giảm xác suất lớp k. Dùng được cho mọi mô hình, kể cả ViT."""
    step, fill, images = SIZE // grid, x.mean((0, 1)).astype(np.uint8), [x]
    for r in range(grid):
        for c in range(grid):
            z = x.copy()
            z[r * step:(r + 1) * step, c * step:(c + 1) * step] = fill
            images.append(z)
    p = probs(model, images)[:, k]
    heat = np.clip(p[0] - p[1:], 0, None).reshape(grid, grid).astype(np.float32)
    drop = float(heat.max())
    return np.clip(cv2.resize(heat / (drop + 1e-9), (SIZE, SIZE), interpolation=cv2.INTER_CUBIC), 0, 1), drop
