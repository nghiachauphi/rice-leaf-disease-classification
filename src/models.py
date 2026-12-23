"""Bốn mô hình so sánh: CNN tự xây dựng, ResNet-50, EfficientNet-B0, Vision Transformer."""
import glob
import os

import timm
import torch
import torch.nn as nn

TIMM = {"ResNet-50": "resnet50.ra_in1k",
        "EfficientNet-B0": "efficientnet_b0.ra_in1k",
        "ViT-S/16": "vit_relpos_small_patch16_224.sw_in1k"}
MODELS = ["CNN", *TIMM]
PARTS = ("ResNet-50", "ViT-S/16")
ENSEMBLE = " + ".join(PARTS)              # trung bình xác suất của hai mô hình tốt nhất


class SimpleCNN(nn.Module):
    """CNN 4 khối tích chập, huấn luyện từ đầu (mô hình đối chứng)."""

    def __init__(self, n_classes=6, widths=(32, 64, 128, 256)):
        super().__init__()
        layers, c = [], 3
        for w in widths:
            layers += [nn.Conv2d(c, w, 3, padding=1, bias=False), nn.BatchNorm2d(w),
                       nn.ReLU(inplace=True), nn.MaxPool2d(2)]
            c = w
        self.features = nn.Sequential(*layers)
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(0.3), nn.Linear(c, n_classes))

    def forward(self, x):
        return self.head(self.features(x))


class Ensemble(nn.Module):
    """Trung bình xác suất của các mô hình. Trả về log xác suất để softmax cho lại đúng trung bình đó."""

    def __init__(self, models):
        super().__init__()
        self.models = nn.ModuleList(models)

    def forward(self, x):
        return torch.stack([m(x).softmax(1) for m in self.models]).mean(0).clamp_min(1e-9).log()


def build(name, n_classes=6, weights_dir=None):
    """weights_dir: thư mục chứa file .pth tải sẵn (dùng khi máy không truy cập được Hugging Face)."""
    if name == "CNN":
        return SimpleCNN(n_classes)
    kw = {}
    if weights_dir:
        stem = TIMM[name].split(".")[0].split("_224")[0]
        kw["pretrained_cfg_overlay"] = dict(file=glob.glob(os.path.join(weights_dir, stem + "*.pth"))[0])
    return timm.create_model(TIMM[name], pretrained=True, num_classes=n_classes, **kw)


def param_groups(name, model):
    """Fine-tune: thân mạng pretrained học chậm (1e-4), lớp phân loại mới học nhanh (1e-3)."""
    if name == "CNN":
        return [dict(params=model.parameters(), lr=1e-3)]
    head = {id(p) for p in model.get_classifier().parameters()}
    return [dict(params=[p for p in model.parameters() if id(p) not in head], lr=1e-4),
            dict(params=[p for p in model.parameters() if id(p) in head], lr=1e-3)]
