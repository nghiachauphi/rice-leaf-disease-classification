"""Vẽ hình minh họa dữ liệu, tiền xử lý và các ảnh gần giống nhau.

python figures.py --out ../results
"""
import argparse
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

from data import CLASSES, MEAN, ROOT, SOURCE_VI, STD, TRAIN_TF, VI, read, read_splits

plt.rcParams.update({"font.family": ["Times New Roman", "Liberation Serif", "DejaVu Serif"], "font.size": 12})


def clean(ax):
    ax.set(xticks=[], yticks=[])
    ax.spines[:].set_visible(False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="../results")
    a = ap.parse_args()
    paths, y, group, _, source = read_splits()
    img = lambda i: read(os.path.join(ROOT, paths[i]))[1]
    save = lambda n: (plt.tight_layout(), plt.savefig(os.path.join(a.out, n), dpi=170), plt.close())
    rng = np.random.default_rng(0)

    fig, ax = plt.subplots(3, 8, figsize=(13, 5.6))
    for c in range(len(CLASSES)):
        src = [s for s in SOURCE_VI if ((source == s) & (y == c)).any()]
        for k in range(4):                                               # lần lượt từng nguồn để thấy độ đa dạng
            i = rng.choice(np.where((source == src[k % len(src)]) & (y == c))[0])
            x = ax[c // 2, (c % 2) * 4 + k]
            x.imshow(img(i))
            clean(x)
        ax[c // 2, (c % 2) * 4].set_title(f"{VI[c]} ({CLASSES[c]})", loc="left", fontsize=13)
    save("samples.png")

    x0 = img(np.where(y == 1)[0][40])
    torch.manual_seed(1)
    aug = lambda: np.clip(TRAIN_TF(x0).permute(1, 2, 0).numpy() * STD + MEAN, 0, 1)
    fig, ax = plt.subplots(1, 5, figsize=(13, 3))
    for x, i, t in zip(ax, [x0] + [aug() for _ in range(4)], ["(a) Ảnh 224×224"] + [f"({c}) Tăng cường {k}" for k, c in enumerate("bcde", 1)]):
        x.imshow(i)
        x.set_title(t)
        clean(x)
    save("preprocess.png")

    # hai nhóm (khác nhãn) có các ảnh giống nhau nhất
    alike = lambda g: np.corrcoef([img(i)[::8, ::8].ravel() for i in np.where(group == g)[0][:4]]).min()
    big = sorted((g for g in np.unique(group) if 4 <= (group == g).sum() <= 8 and len(set(y[group == g])) == 1), key=alike)[::-1]
    big = [big[0], next(g for g in big if y[group == g][0] != y[group == big[0]][0])]
    fig, ax = plt.subplots(2, 4, figsize=(11, 5.8))
    for r, g in enumerate(big[:2]):
        for k, i in enumerate(np.where(group == g)[0][:4]):
            ax[r, k].imshow(img(i))
            clean(ax[r, k])
        ax[r, 0].set_ylabel(f"Nhóm {r + 1}: {VI[y[i]]}")
    save("groups.png")
