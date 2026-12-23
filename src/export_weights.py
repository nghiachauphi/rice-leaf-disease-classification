"""Chuyển trọng số vòng 0 từ runs/*.pt sang float16 trong weights/ cho ứng dụng web.

python export_weights.py --runs ../runs --out ../weights

Float16 giảm một nửa dung lượng nên mỗi file dưới 50 MB, đưa thẳng lên GitHub được. Khi nạp, PyTorch tự đổi về float32.
"""
import argparse
import json
import os
import time

import torch

from gradcam import load
from models import MODELS

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="../runs")
    ap.add_argument("--out", default="../weights")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ms = {}
    for name in MODELS:
        slug = name.replace("/", "-")
        state = torch.load(os.path.join(a.runs, slug + "_s0_f0.pt"), map_location="cpu", weights_only=True)
        out = os.path.join(a.out, slug + ".pt")
        torch.save({k: v.half() if v.is_floating_point() else v for k, v in state.items()}, out)
        model, x, t = load(name, out), torch.randn(1, 3, 224, 224), []
        with torch.no_grad():
            for _ in range(30):
                t0 = time.perf_counter()
                model(x)
                t.append((time.perf_counter() - t0) * 1000)
        ms[name] = sorted(t)[15]                    # trung vị, từng ảnh một, trên CPU
        print(f"{name}: {os.path.getsize(out) / 1e6:.1f} MB, {ms[name]:.0f} ms/image (CPU)")
    with open(os.path.join(a.out, "cpu_ms.json"), "w") as f:
        json.dump(ms, f, indent=1)
