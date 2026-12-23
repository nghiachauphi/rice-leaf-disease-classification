"""Dự đoán bệnh cho một ảnh lá lúa.

python predict.py --image la.jpg --model ResNet-50 --ckpt ../runs/ResNet-50_s0_f0.pt
"""
import argparse

import cv2
import timm
import torch

from data import CLASSES, EVAL_TF, SIZE, crop_leaf
from models import MODELS, TIMM, SimpleCNN

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--model", default="ResNet-50", choices=MODELS)
    ap.add_argument("--ckpt", required=True)
    a = ap.parse_args()
    m = SimpleCNN() if a.model == "CNN" else timm.create_model(TIMM[a.model], pretrained=False, num_classes=len(CLASSES))
    m.load_state_dict(torch.load(a.ckpt, map_location="cpu", weights_only=True))
    img = cv2.imread(a.image)
    if img is None:
        raise SystemExit("Không đọc được ảnh: " + a.image)
    img = cv2.cvtColor(cv2.resize(crop_leaf(img), (SIZE, SIZE), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB)
    with torch.no_grad():
        p = m.eval()(EVAL_TF(img)[None]).softmax(1)[0]
    for i in p.argsort(descending=True):
        print(f"{CLASSES[int(i)]:24s}{p[i] * 100:6.1f}%")
