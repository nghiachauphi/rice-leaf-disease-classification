"""Đọc và chia ảnh lá lúa 6 nhãn từ bốn nguồn: Rice Disease Dataset (Kaggle), Sethy, RiceLeafBD và IoT-RiceMobileNet.

Ảnh được chọn và cách chia nằm trong splits.csv, do make_splits.py tạo. Bộ UCI chỉ dùng để kiểm tra, không huấn luyện.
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
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPLITS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "splits.csv")

_BD = "dataset_ngoai/riceleafbd/RiceLeafBD A Real-Field Image Dataset for Rice Lea/Original Images/Original Images"
SOURCES = {                                 # nguồn: (thư mục, {nhãn: thư mục con}); nhãn theo thứ tự CLASSES
    "kaggle": ("dataset_kaggle/Rice_Leaf_AUG", dict(enumerate(CLASSES))),
    "sethy": ("dataset_ngoai/sethy/Rice Leaf Disease Images", {0: "Bacterialblight", 1: "Brownspot", 3: "Blast"}),
    "riceleafbd": (_BD, {0: "Bacterial Leaf Blight", 1: "Brown Spot", 2: "Healthy Leaf"}),
    "iot": ("dataset_ngoai/iot", dict(enumerate(CLASSES[:5]))),
    "uci": ("dataset_ngoai/uci", {0: "Bacterial leaf blight", 1: "Brown spot"}),
}
TRAIN_SOURCES, EXTERNAL = ("kaggle", "sethy", "riceleafbd", "iot"), "uci"
SOURCE_VI = {"kaggle": "Kaggle", "sethy": "Sethy", "riceleafbd": "RiceLeafBD", "iot": "IoT-RiceMobileNet", "uci": "UCI"}


def resize_rgb(img):
    """BGR bất kỳ cỡ -> RGB 224x224."""
    return cv2.cvtColor(cv2.resize(img, (SIZE, SIZE), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)


def read(path):
    """Trả về (mã MD5, ảnh RGB 224x224) hoặc (MD5, None) nếu ảnh hỏng."""
    with open(path, "rb") as f:
        raw = f.read()
    img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    return hashlib.md5(raw).hexdigest(), None if img is None else resize_rgb(img)


def scan(sources):
    """Liệt kê ảnh của các nguồn: [(đường dẫn tính từ thư mục dự án, nhãn, nguồn)]. Bỏ aug_* của Kaggle."""
    out = []
    for name in sources:
        root, dirs = SOURCES[name]
        for label, d in dirs.items():
            folder = f"{root}/{d}"
            out += [(f"{folder}/{n}", label, name) for n in sorted(os.listdir(os.path.join(ROOT, folder)))
                    if n.lower().endswith((".jpg", ".jpeg", ".png")) and not n.startswith("aug")]
    return out


def load_images(paths):
    with ThreadPoolExecutor(8) as pool:
        X = list(pool.map(lambda p: read(os.path.join(ROOT, p))[1], paths))
    bad = [p for p, x in zip(paths, X) if x is None]
    assert not bad, f"Ảnh hỏng: {bad[:3]}"
    return np.stack(X)


def read_splits(path=SPLITS):
    """Trả về (đường dẫn, nhãn, nhóm, phần, nguồn)."""
    with open(path, encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    col = lambda k: np.array([int(r[k]) for r in rows])
    return [r["image"] for r in rows], col("label"), col("group"), col("part"), np.array([r["source"] for r in rows])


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
