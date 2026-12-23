"""Vẽ hình minh họa dữ liệu, các bước tiền xử lý và tăng cường dữ liệu."""
import argparse, glob, os
import cv2
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
from data import CLASSES, MEAN, STD, TRAIN_TF, crop_leaf
VI = ["Bạc lá\n(Bacterial leaf blight)", "Đốm nâu\n(Brown spot)", "Than lá\n(Leaf smut)"]
plt.rcParams.update({"font.family": ["Liberation Serif", "DejaVu Serif"], "font.size": 12})
ap = argparse.ArgumentParser(); ap.add_argument("--data", required=True); ap.add_argument("--ext"); ap.add_argument("--out", default="../results")
a = ap.parse_args()
rd = lambda p: cv2.imread(p)[..., ::-1].copy()
files = {c: sorted(glob.glob(os.path.join(a.data, c, "*"))) for c in CLASSES}
sq = lambda im: cv2.resize(im, (224, 224), interpolation=cv2.INTER_AREA)
crop = lambda im: crop_leaf(im[..., ::-1].copy())[..., ::-1]

fig, ax = plt.subplots(3, 5, figsize=(11, 6.8))
for r, c in enumerate(CLASSES):
    for k, i in enumerate([1, 9, 17, 25, 33]):
        ax[r, k].imshow(sq(crop(rd(files[c][i])))); ax[r, k].set(xticks=[], yticks=[]); ax[r, k].spines[:].set_visible(False)
    ax[r, 0].set_ylabel(VI[r], fontsize=13)
plt.tight_layout(); plt.savefig(a.out + "/samples.png", dpi=170); plt.close()

big = [f for f in files[CLASSES[1]] if cv2.imread(f).shape[1] == 3081][3]
im = rd(big); torch.manual_seed(1)
aug = lambda: np.clip(TRAIN_TF(sq(crop(im))).permute(1, 2, 0).numpy() * STD + MEAN, 0, 1)
fig, ax = plt.subplots(1, 6, figsize=(13, 2.5), width_ratios=[2.6, 1.9, 1, 1, 1, 1])
for x, i, t in zip(ax, [im, crop(im), sq(crop(im)), aug(), aug(), aug()],
                   ["(a) Ảnh gốc 3081×897", "(b) Cắt nền theo phiến lá", "(c) 224×224", "(d) Tăng cường 1", "(e) Tăng cường 2", "(f) Tăng cường 3"]):
    x.imshow(i); x.set_title(t, fontsize=12); x.axis("off")
plt.tight_layout(); plt.savefig(a.out + "/preprocess.png", dpi=170); plt.close()

if a.ext:
    fig, ax = plt.subplots(2, 4, figsize=(10, 5))
    lab = files[CLASSES[0]][5:30:15] + files[CLASSES[1]][25:36:10]
    pick = lambda c: [f for f in sorted(glob.glob(os.path.join(a.ext, c, "*.jpg"))) if not os.path.basename(f).startswith("aug") and "Copy" not in f]
    fld = pick("Bacterial Leaf Blight")[10:60:40] + pick("Brown Spot")[20:100:60]
    for r, fs in enumerate([lab, fld]):
        for k, f in enumerate(fs[:4]):
            ax[r, k].imshow(sq(crop(rd(f)) if r == 0 else rd(f))); ax[r, k].set(xticks=[], yticks=[]); ax[r, k].spines[:].set_visible(False)
            if r == 0: ax[r, k].set_title(["Bạc lá", "Bạc lá", "Đốm nâu", "Đốm nâu"][k])
    ax[0, 0].set_ylabel("Ảnh UCI (nền trắng)"); ax[1, 0].set_ylabel("Ảnh ngoài đồng")
    plt.tight_layout(); plt.savefig(a.out + "/domain.png", dpi=170); plt.close()
