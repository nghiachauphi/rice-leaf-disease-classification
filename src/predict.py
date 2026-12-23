"""Dự đoán bệnh cho một ảnh lá lúa.

python predict.py --image la.jpg --model ViT-S/16 --ckpt ../weights/ViT-S-16.pt
"""
import argparse

import torch

from data import CLASSES, EVAL_TF, VI, read
from gradcam import load
from models import MODELS

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--model", default="ViT-S/16", choices=MODELS)
    ap.add_argument("--ckpt", required=True)
    a = ap.parse_args()
    img = read(a.image)[1]
    if img is None:
        raise SystemExit("Không đọc được ảnh: " + a.image)
    with torch.no_grad():
        p = load(a.model, a.ckpt)(EVAL_TF(img)[None]).softmax(1)[0]
    for i in p.argsort(descending=True):
        print(f"{CLASSES[int(i)]:24s}{VI[int(i)]:14s}{p[i] * 100:6.1f}%")
