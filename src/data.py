"""Đọc, làm sạch và chia dữ liệu Rice Disease Dataset (Kaggle, 6 nhãn).

Chỉ dùng ảnh gốc: bỏ ảnh tăng cường sẵn (aug_*) và ảnh trùng. Cách chia nằm trong splits.csv, do make_splits.py tạo.
"""
import csv
import hashlib
import os
from concurrent.futures import ThreadPoolExecutor

import cv2
import numpy as np
import torch
from torch.utils.data import Dataset
from torchvision import transforms as T

CLASSES = ["Bacterial Leaf Blight", "Brown Spot", "Healthy Rice Leaf", "Leaf Blast", "Leaf scald", "Sheath Blight"]
VI = ["Bạc lá", "Đốm nâu", "Lá khỏe", "Đạo ôn", "Cháy bìa lá", "Khô vằn"]
SIZE, FOLDS = 224, 5
MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)
SPLITS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "splits.csv")


def resize_rgb(img):
    """BGR bất kỳ cỡ -> RGB 224x224."""
    return cv2.cvtColor(cv2.resize(img, (SIZE, SIZE), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)


def read(path):
    """Trả về (mã MD5, ảnh RGB 224x224) hoặc (MD5, None) nếu ảnh hỏng."""
    with open(path, "rb") as f:
        raw = f.read()
    img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    return hashlib.md5(raw).hexdigest(), None if img is None else resize_rgb(img)


def load_folder(root):
    """Đọc ảnh gốc từ root/<tên lớp>/. Trả về (X, y, đường dẫn tương đối); bỏ aug_*, ảnh hỏng và ảnh trùng MD5."""
    files = [(c, n) for c in CLASSES for n in sorted(os.listdir(os.path.join(root, c)))
             if n.lower().endswith((".jpg", ".jpeg", ".png")) and not n.startswith("aug")]
    with ThreadPoolExecutor(4) as pool:
        loaded = pool.map(lambda f: read(os.path.join(root, *f)), files)
        X, y, paths, seen = [], [], [], set()
        for (c, n), (digest, img) in zip(files, loaded):
            if img is None or digest in seen:
                continue
            seen.add(digest)
            X.append(img)
            y.append(CLASSES.index(c))
            paths.append(f"{c}/{n}")
    return np.stack(X), np.array(y), paths


def read_splits(path=SPLITS):
    """Trả về (đường dẫn, nhãn, nhóm, phần) theo đúng thứ tự của load_folder."""
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    col = lambda k: np.array([int(r[k]) for r in rows])
    return [r["image"] for r in rows], col("label"), col("group"), col("part")


def folds(part, k=FOLDS):
    """Mỗi vòng: phần i làm test, phần kế tiếp làm validation, 3 phần còn lại làm train."""
    for i in range(k):
        va = (i + 1) % k
        yield i, *(np.where(m)[0] for m in ((part != i) & (part != va), part == va, part == i))


TRAIN_TF = T.Compose([
    T.ToPILImage(),
    T.RandomResizedCrop(SIZE, scale=(0.7, 1.0), ratio=(0.8, 1.25)),
    T.RandomHorizontalFlip(), T.RandomVerticalFlip(),
    T.RandomRotation(15, fill=tuple(int(m * 255) for m in MEAN)),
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


def batches(ds, size, shuffle=False, threads=4):
    """Đọc theo lô, biến đổi ảnh bằng nhiều luồng (nhẹ RAM hơn nhiều tiến trình)."""
    order = torch.randperm(len(ds)).tolist() if shuffle else list(range(len(ds)))
    with ThreadPoolExecutor(threads) as pool:
        for s in range(0, len(order), size):
            x, y = zip(*pool.map(ds.__getitem__, order[s:s + size]))
            yield torch.stack(x), torch.tensor(y)
