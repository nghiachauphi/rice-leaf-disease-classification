"""Tạo trọng số gọn cho app Streamlit: huấn luyện vòng 0 (seed 0) của mỗi mô hình, lưu dạng float16 vào weights/.

python export_weights.py --data ../dataset --out ../weights

Float16 giảm một nửa dung lượng nên mỗi file dưới 50 MB, đưa thẳng lên GitHub được. Khi nạp, PyTorch tự đổi về float32.
"""
import argparse
import json
import os

import torch

from data import CLASSES, folds, load_folder
from models import MODELS, SimpleCNN, TIMM
from train import predict, run

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default="../weights")
    ap.add_argument("--models", nargs="+", default=MODELS, choices=MODELS)
    ap.add_argument("--weights-dir")
    ap.add_argument("--threads", type=int)
    a = ap.parse_args()
    if a.threads:
        torch.set_num_threads(a.threads)
    os.makedirs(a.out, exist_ok=True)
    X, y, paths = load_folder(a.data)
    _, tr, va, te = next(folds(y, 0))
    for name in a.models:
        stem = os.path.join(a.out, name.replace("/", "-"))
        run(name, X, y, tr, va, te, 0, a.weights_dir, ckpt=stem + ".pt")
        state = torch.load(stem + ".pt", map_location="cpu", weights_only=True)
        state = {k: v.half() if v.is_floating_point() else v for k, v in state.items()}
        torch.save(state, stem + ".pt")
        # đo lại trên đúng file float16 sẽ được phát hành
        if name == "CNN":
            m = SimpleCNN()
        else:
            import timm
            m = timm.create_model(TIMM[name], pretrained=False, num_classes=len(CLASSES))
        m.load_state_dict(state)
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        p = predict(m.to(dev, memory_format=torch.channels_last), X[te], y[te]).argmax(1)
        info = dict(model=name, seed=0, fold=0, n_test=len(te), test_acc=float((p == y[te]).mean()),
                    test_images=[paths[i].replace("\\", "/") for i in te])
        with open(stem + ".json", "w", encoding="utf-8") as f:
            json.dump(info, f, indent=1, ensure_ascii=False)
        print(f"{name}: test acc {info['test_acc']:.3f}, {os.path.getsize(stem + '.pt') / 1e6:.1f} MB", flush=True)
