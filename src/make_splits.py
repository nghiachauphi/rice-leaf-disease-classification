"""Gom các ảnh gần giống nhau thành nhóm rồi chia 5 phần, ghi vào splits.csv.

python make_splits.py --data ../dataset_kaggle/Rice_Leaf_AUG

Nhiều ảnh trong bộ dữ liệu chụp cùng một lá, cách nhau vài giây. Nếu chia ngẫu nhiên, ảnh của cùng một lá sẽ nằm ở
cả train lẫn test và làm accuracy cao giả. Hai ảnh vào cùng nhóm khi độ tương đồng cosine giữa hai vector đặc trưng
(EfficientNet-B0 học trên ImageNet) từ 0,92 trở lên, hoặc khi chụp cách nhau không quá 10 giây.
"""
import argparse
import csv
import re
from datetime import datetime

import numpy as np
import timm
import torch
from sklearn.model_selection import StratifiedGroupKFold

from data import EVAL_TF, FOLDS, SPLITS, LeafSet, batches, load_folder

SIM, SECONDS = 0.92, 10


def taken_at(name):
    m = re.search(r"(\d{8})_(\d{6})", name)
    return datetime.strptime(m[1] + m[2], "%Y%m%d%H%M%S").timestamp() if m else None


def groups(X, y, paths):
    model = timm.create_model("efficientnet_b0.ra_in1k", pretrained=True, num_classes=0).eval()
    with torch.no_grad():
        E = torch.cat([model(b) for b, _ in batches(LeafSet(X, y, EVAL_TF), 32)])
    G = torch.nn.functional.normalize(E).numpy()
    G, t, root = G @ G.T, [taken_at(p) for p in paths], list(range(len(y)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for i in range(len(y)):
        for j in range(i):
            if G[i, j] >= SIM or (t[i] and t[j] and abs(t[i] - t[j]) <= SECONDS):
                root[find(i)] = find(j)
    return np.unique([find(i) for i in range(len(y))], return_inverse=True)[1]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    a = ap.parse_args()
    X, y, paths = load_folder(a.data)
    g = groups(X, y, paths)
    part = np.zeros(len(y), int)
    for k, (_, te) in enumerate(StratifiedGroupKFold(FOLDS, shuffle=True, random_state=0).split(X, y, g)):
        part[te] = k
    with open(SPLITS, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["image", "label", "group", "part"])
        w.writerows(zip(paths, y, g, part))
    print(len(y), "images,", g.max() + 1, "groups")
    for k in range(FOLDS):
        print("part", k, np.bincount(y[part == k]))
