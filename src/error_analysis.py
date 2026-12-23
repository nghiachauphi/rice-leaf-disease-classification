"""Vẽ Grad-CAM và các ảnh dự đoán sai. Cần file .pt của ResNet-50 trong runs/ (do train.py tạo).

python error_analysis.py --data ../dataset_kaggle/Rice_Leaf_AUG --runs ../runs --out ../results
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from data import VI, read, read_splits
from evaluate import load_runs, pool
from figures import clean
from gradcam import gradcam, load, overlay
from models import MODELS


def title(p, y):
    t = p.argmax()
    return f"{VI[y]}\n→ {VI[t]} ({p[t] * 100:.0f}%)"


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--runs", default="../runs")
    ap.add_argument("--out", default="../results")
    a = ap.parse_args()
    paths, y, group, _ = read_splits()
    img = lambda i: read(os.path.join(a.data, paths[i]))[1]
    P = {m: pool(load_runs(a.runs, m), len(y)) for m in MODELS}

    p, fold = P["ResNet-50"]
    right = p.argmax(1) == y
    ok = [max(np.where(right & (y == c))[0], key=lambda i: p[i].max()) for c in (0, 1, 3, 5)]
    bad, seen = [], set()
    for i in sorted(np.where(~right)[0], key=lambda i: -p[i].max()):       # mỗi nhóm ảnh chỉ lấy một ảnh sai
        if group[i] not in seen and len(bad) < 4:
            bad.append(i)
            seen.add(group[i])
    fig, ax = plt.subplots(2, 8, figsize=(16, 5))
    for k, i in enumerate(ok + bad):
        x = img(i)
        cam, q, _ = gradcam("ResNet-50", load("ResNet-50", os.path.join(a.runs, f"ResNet-50_s0_f{fold[i]}.pt")), x)
        assert abs(q - p[i]).max() < 0.02, (paths[i], q, p[i])             # đúng mô hình đã dự đoán ảnh này
        ax[0, k].imshow(x)
        ax[1, k].imshow(overlay(x, cam))
        ax[0, k].set_title(title(p[i], y[i]), color="#1b5e20" if right[i] else "#b00020", fontsize=12)
        clean(ax[0, k])
        clean(ax[1, k])
        print("ResNet-50", paths[i], title(p[i], y[i]).replace("\n", " "))
    ax[0, 0].set_ylabel("Ảnh đầu vào")
    ax[1, 0].set_ylabel("Grad-CAM")
    plt.tight_layout()
    plt.savefig(os.path.join(a.out, "gradcam.png"), dpi=150)
    plt.close()

    best = max(MODELS, key=lambda m: (P[m][0].argmax(1) == y).mean())
    p = P[best][0]
    bad, seen = [], set()
    for i in sorted(np.where(p.argmax(1) != y)[0], key=lambda i: -p[i].max()):
        if group[i] not in seen and len(bad) < 14:
            bad.append(i)
            seen.add(group[i])
    fig, ax = plt.subplots(2, 7, figsize=(14, 5.6))
    for x, i in zip(ax.flat, bad):
        x.imshow(img(i))
        x.set_title(title(p[i], y[i]), fontsize=11)
        clean(x)
        print(best, paths[i], title(p[i], y[i]).replace("\n", " "))
    plt.tight_layout()
    plt.savefig(os.path.join(a.out, "errors.png"), dpi=150)
    plt.close()
