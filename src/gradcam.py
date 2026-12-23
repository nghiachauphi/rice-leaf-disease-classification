"""Grad-CAM: vùng ảnh nào quyết định dự đoán. Dùng được cho cả bốn mô hình."""
import cv2
import numpy as np
import torch

from data import CLASSES, EVAL_TF
from models import build

LAYER = {"ResNet-50": lambda m: m.layer4[-1], "EfficientNet-B0": lambda m: m.bn2, "CNN": lambda m: m.features[-2],
         "ViT-S/16": lambda m: m.blocks[-1].norm1}


def load(name, ckpt):
    import timm
    from models import TIMM
    m = build(name) if name == "CNN" else timm.create_model(TIMM[name], pretrained=False, num_classes=len(CLASSES))
    m.load_state_dict(torch.load(ckpt, map_location="cpu", weights_only=True))
    return m.eval()


def gradcam(name, model, img, target=None):
    """img: RGB uint8 224x224. Trả về (heatmap 0..1, xác suất, lớp được giải thích)."""
    keep = {}
    hook = LAYER[name](model).register_forward_hook(lambda m, i, o: keep.update(a=o))
    out = model(EVAL_TF(img)[None])
    hook.remove()
    k = int(out.argmax()) if target is None else target
    g, = torch.autograd.grad(out[0, k], keep["a"])
    a = keep["a"]
    if a.ndim == 3:  # ViT: chuỗi 196 mảnh -> lưới 14x14 (mô hình này không có class token)
        n = int(a.shape[1] ** 0.5)
        a, g = (t.transpose(1, 2).reshape(1, -1, n, n) for t in (a, g))
    cam = (g.mean((2, 3), keepdim=True) * a).sum(1)[0].relu().detach().numpy()
    cam = cv2.resize(cam / (cam.max() + 1e-9), (img.shape[1], img.shape[0]))
    return cam, out.softmax(1)[0].detach().numpy(), k


def overlay(img, cam):
    heat = cv2.applyColorMap(np.uint8(255 * cam), cv2.COLORMAP_JET)[..., ::-1]
    return cv2.addWeighted(img, 0.55, heat, 0.45, 0)
