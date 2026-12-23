"""Các phép phân tích cho ứng dụng web: chất lượng ảnh, vùng tổn thương, độ ổn định và vùng ảnh hưởng."""
import cv2
import numpy as np
import torch

from data import EVAL_TF, SIZE

WHITE_BORDER = 0.3      # dưới mức này coi như ảnh không có nền trắng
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


def lesions(img):
    """Ước tính vùng tổn thương theo màu, chỉ dùng cho ảnh nền trắng.

    Phiến lá là vùng có màu lớn nhất đã lấp lỗ; tổn thương là phần không còn xanh (nâu, vàng cam, xám trắng).
    Trả về (ảnh RGB tô vùng tổn thương, tỷ lệ diện tích, số vết) hoặc None nếu không tách được lá.
    """
    s = shrink(img)
    hsv = cv2.cvtColor(cv2.GaussianBlur(s, (3, 3), 0), cv2.COLOR_BGR2HSV)
    H, S = hsv[..., 0], hsv[..., 1]
    m = cv2.morphologyEx((S > 60).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if not cs or cv2.contourArea(max(cs, key=cv2.contourArea)) < 0.03 * m.size:
        return None
    leaf = cv2.drawContours(np.zeros_like(m), [max(cs, key=cv2.contourArea)], -1, 1, -1)
    inner = cv2.erode(leaf, np.ones((5, 5), np.uint8))      # bỏ mép lá vì màu lẫn với nền
    bad = inner & ((H < 22) | (H > 150) | (S < 60)).astype(np.uint8)
    bad = cv2.morphologyEx(bad, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, _, stats, _ = cv2.connectedComponentsWithStats(bad)
    rgb = cv2.cvtColor(s, cv2.COLOR_BGR2RGB)
    out = rgb.copy()
    out[bad > 0] = (0.35 * rgb[bad > 0] + 0.65 * np.array([220, 30, 60])).astype(np.uint8)
    edges, _ = cv2.findContours(leaf, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(out, edges, -1, (30, 90, 220), 2)
    return out, float(bad.sum() / max(1, inner.sum())), int((stats[1:, 4] >= 12).sum())


@torch.no_grad()
def probs(model, images, batch=16):
    x = torch.stack([EVAL_TF(i) for i in images])
    return torch.cat([model(b).softmax(1) for b in x.split(batch)]).numpy()


def flips(x):
    """Ảnh gốc và 3 bản lật (ngang, dọc, cả hai): bệnh không đổi nên dự đoán cũng không nên đổi."""
    return [x, x[:, ::-1].copy(), x[::-1].copy(), x[::-1, ::-1].copy()]


def entropy(p):
    """Entropy chuẩn hóa: 0 là chắc chắn, 1 là ba lớp ngang nhau."""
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
