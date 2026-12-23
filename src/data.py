"""Đọc, làm sạch, cắt nền và chia dữ liệu Rice Leaf Diseases (UCI, 120 ảnh, 3 lớp)."""
import hashlib
import os

import cv2
import numpy as np
import torch
from sklearn.model_selection import StratifiedKFold
from torch.utils.data import Dataset
from torchvision import transforms as T

CLASSES = ["Bacterial leaf blight", "Brown spot", "Leaf smut"]
SIZE = 224
MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)


def crop_leaf(img, sat=60, pad=0.03):
    """Cắt khung bao quanh phiến lá: nền trắng có độ bão hòa màu thấp nên tách được bằng kênh S."""
    small = cv2.resize(img, None, fx=min(1, 800 / img.shape[1]), fy=min(1, 800 / img.shape[1]),
                       interpolation=cv2.INTER_AREA)
    mask = (cv2.cvtColor(small, cv2.COLOR_BGR2HSV)[..., 1] > sat).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask)
    if n < 2:
        return img
    x, y, w, h, area = stats[1 + stats[1:, 4].argmax()]
    if area < 0.03 * mask.size:            # không tìm thấy lá đáng tin cậy -> giữ nguyên ảnh
        return img
    k = img.shape[1] / small.shape[1]
    px, py = int(w * pad), int(h * pad)
    y0, y1 = max(0, int((y - py) * k)), int((y + h + py) * k)
    x0, x1 = max(0, int((x - px) * k)), int((x + w + px) * k)
    return img[y0:y1, x0:x1]


def load_folder(root, classes=CLASSES, crop=True, keep=lambda name: True):
    """Trả về (ảnh RGB uint8 224x224, nhãn, đường dẫn); bỏ ảnh hỏng và ảnh trùng MD5."""
    X, y, paths, seen = [], [], [], set()
    for label, cls in enumerate(classes):
        folder = os.path.join(root, cls)
        for name in sorted(os.listdir(folder)):
            if not name.lower().endswith((".jpg", ".jpeg", ".png")) or not keep(name):
                continue
            raw = open(os.path.join(folder, name), "rb").read()
            digest = hashlib.md5(raw).hexdigest()
            img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
            if img is None or digest in seen:
                continue
            seen.add(digest)
            if crop:
                img = crop_leaf(img)
            img = cv2.resize(img, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
            X.append(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            y.append(label)
            paths.append(os.path.join(cls, name))
    return np.stack(X), np.array(y), paths


def folds(y, seed, k=5):
    """5-fold phân tầng. Mỗi vòng: 1 phần test, phần kế tiếp làm validation, 3 phần train (72/24/24)."""
    parts = [te for _, te in StratifiedKFold(k, shuffle=True, random_state=seed).split(y, y)]
    for i in range(k):
        va, te = parts[(i + 1) % k], parts[i]
        tr = np.concatenate([parts[j] for j in range(k) if j not in (i, (i + 1) % k)])
        yield i, tr, va, te


TRAIN_TF = T.Compose([
    T.ToPILImage(),
    T.RandomResizedCrop(SIZE, scale=(0.7, 1.0), ratio=(0.8, 1.25)),
    T.RandomHorizontalFlip(), T.RandomVerticalFlip(),
    T.RandomRotation(15, fill=255),
    T.ColorJitter(0.2, 0.2, 0.2, 0.02),
    T.ToTensor(), T.Normalize(MEAN, STD)])
EVAL_TF = T.Compose([T.ToPILImage(), T.ToTensor(), T.Normalize(MEAN, STD)])


class LeafSet(Dataset):
    def __init__(self, X, y, tf):
        self.X, self.y, self.tf = X, y, tf

    def __len__(self):
        return len(self.y)

    def __getitem__(self, i):
        return self.tf(self.X[i]), int(self.y[i])
