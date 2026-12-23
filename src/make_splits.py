"""Chọn ảnh gốc từ các nguồn, gom ảnh gần giống nhau thành nhóm rồi chia 5 phần. Kết quả ghi vào splits.csv.

python make_splits.py

Bộ Sethy gồm nhiều bản xoay/lật của cùng một ảnh, và các nguồn có ảnh trùng nhau. Vì vậy đặc trưng của mỗi ảnh là trung
bình EfficientNet-B0 (ImageNet) trên 8 bản xoay/lật, rồi so bằng cosine:
- từ 0,96: coi là cùng một ảnh. Kaggle giữ hết ảnh khác MD5; nguồn khác chỉ giữ một ảnh có độ phân giải cao nhất.
- từ 0,92, hoặc chụp cách nhau không quá 10 giây: cùng nhóm, luôn nằm trong cùng một phần.
Ảnh thuộc cùng nhóm với bộ kiểm tra ngoài (UCI) bị loại khỏi tập huấn luyện.
"""
import csv
import re
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import hashlib
import os

import cv2
import numpy as np
import timm
import torch
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.model_selection import StratifiedGroupKFold

from data import CLASSES, EVAL_TF, EXTERNAL, FOLDS, ROOT, SPLITS, TRAIN_SOURCES, resize_rgb, scan

SAME, SIM, SECONDS = 0.96, 0.92, 10
DEV = "cuda" if torch.cuda.is_available() else "cpu"


def taken_at(path):
    m = re.search(r"(20\d{6})_?(\d{6})", os.path.basename(path))
    try:
        return datetime.strptime(m[1] + m[2], "%Y%m%d%H%M%S").timestamp() if m else None
    except ValueError:
        return None


def load(path):
    raw = open(os.path.join(ROOT, path), "rb").read()
    img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    return None if img is None else (hashlib.md5(raw).hexdigest(), img.shape[0] * img.shape[1], resize_rgb(img))


@torch.no_grad()
def features(X):
    if getattr(torch.version, "hip", None) and os.name == "nt":
        torch.backends.cudnn.enabled = False
    model, out = timm.create_model("efficientnet_b0.ra_in1k", pretrained=True, num_classes=0).eval().to(DEV), []
    for i in range(0, len(X), 32):
        x, e = torch.stack([EVAL_TF(v) for v in X[i:i + 32]]).to(DEV), 0
        for r in range(4):
            q = torch.rot90(x, r, (2, 3))
            e = e + model(q) + model(q.flip(3))
        out.append(torch.nn.functional.normalize(e).cpu())
    return torch.cat(out).numpy()


def components(n, *edges):
    i, j = (np.concatenate(v) for v in zip(*edges))
    return connected_components(coo_matrix((np.ones(len(i)), (i, j)), (n, n)), directed=False)[1]


def select(path, label, source, md5, area, E):
    """Trả về (giữ hay không, nhóm)."""
    n, G = len(path), E @ E.T
    same = components(n, np.where(G >= SAME))
    t = np.array([taken_at(p) or np.nan for p in path])
    close = np.where(np.abs(t[:, None] - t[None]) <= SECONDS)
    group = components(n, np.where(G >= SIM), close)
    keep, seen = np.zeros(n, bool), set()
    for i in np.where(source == "kaggle")[0]:
        keep[i] = md5[i] not in seen
        seen.add(md5[i])
    for c in np.unique(same):
        m = np.where(same == c)[0]
        if (source[m] == "kaggle").any() or len(set(label[m])) > 1:      # đã có trong Kaggle, hoặc các nguồn ghi nhãn khác nhau
            continue
        keep[m[area[m].argmax()]] = True
    keep[np.isin(group, group[source == EXTERNAL])] = False
    return keep, group


if __name__ == "__main__":
    path, label, source = (np.array(v) for v in zip(*scan(TRAIN_SOURCES + (EXTERNAL,))))
    with ThreadPoolExecutor(8) as pool:
        R = list(pool.map(load, path))
    ok = np.array([r is not None for r in R])
    path, label, source, R = path[ok], label[ok], source[ok], [r for r in R if r]
    keep, group = select(path, label, source, [r[0] for r in R], np.array([r[1] for r in R]), features([r[2] for r in R]))
    print("đọc được:", Counter(source.tolist()), "| giữ lại:", Counter(source[keep].tolist()))
    path, y, source, g = path[keep], label[keep], source[keep], np.unique(group[keep], return_inverse=True)[1]
    strata = np.unique([f"{s}-{c}" for s, c in zip(source, y)], return_inverse=True)[1]     # cân bằng cả nhãn lẫn nguồn
    part = np.zeros(len(y), int)
    for k, (_, te) in enumerate(StratifiedGroupKFold(FOLDS, shuffle=True, random_state=0).split(path, strata, g)):
        part[te] = k
    with open(SPLITS, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["image", "label", "group", "part", "source"])
        w.writerows(zip(path, y, g, part, source))
    print(len(y), "ảnh,", g.max() + 1, "nhóm, nhóm lớn nhất", np.bincount(g).max())
    for s in TRAIN_SOURCES:
        print(f"{s:12}", dict(zip(CLASSES, np.bincount(y[source == s], minlength=len(CLASSES)).tolist())))
    for k in range(FOLDS):
        print("phần", k, np.bincount(y[part == k], minlength=len(CLASSES)))
