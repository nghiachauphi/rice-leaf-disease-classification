"""Huấn luyện 5-fold cross-validation, lặp lại với nhiều seed. Kết quả lưu vào runs/*.npz.

python train.py --data ../dataset --models CNN ResNet-50 --seeds 0
"""
import argparse
import os
import time

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader

from data import CLASSES, EVAL_TF, TRAIN_TF, LeafSet, folds, load_folder
from models import MODELS, build, param_groups

EPOCHS = {"CNN": 40}          # CNN học từ đầu nên cần nhiều epoch hơn
DEFAULT_EPOCHS, BATCH = 20, 12
DEV = "cuda" if torch.cuda.is_available() else "cpu"


@torch.no_grad()
def predict(model, X, y):
    model.eval()
    return torch.cat([model(b.to(DEV, memory_format=torch.channels_last)).softmax(1).cpu() for b, _ in DataLoader(LeafSet(X, y, EVAL_TF), 24)]).numpy()


def nll(p, y):
    return float(-np.log(p[np.arange(len(y)), y] + 1e-9).mean())


def run(name, X, y, tr, va, te, seed, weights_dir, ext=None, ckpt=None):
    torch.manual_seed(seed)
    np.random.seed(seed)
    model = build(name, len(CLASSES), weights_dir).to(DEV, memory_format=torch.channels_last)
    epochs = EPOCHS.get(name, DEFAULT_EPOCHS)
    opt = torch.optim.AdamW(param_groups(name, model), weight_decay=0.05)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    loss_fn = nn.CrossEntropyLoss(label_smoothing=0.1)
    loader = DataLoader(LeafSet(X[tr], y[tr], TRAIN_TF), BATCH, shuffle=True)
    best, state, hist, t0 = np.inf, None, [], time.time()
    for ep in range(epochs):
        model.train()
        tot = hit = 0.0
        for xb, yb in loader:
            xb, yb = xb.to(DEV, memory_format=torch.channels_last), yb.to(DEV)
            out = model(xb)
            loss = loss_fn(out, yb)
            opt.zero_grad()
            loss.backward()
            opt.step()
            tot += loss.item() * len(yb)
            hit += (out.argmax(1) == yb).sum().item()
        sched.step()
        pv = predict(model, X[va], y[va])
        vl = nll(pv, y[va])
        hist.append((tot / len(tr), hit / len(tr), vl, (pv.argmax(1) == y[va]).mean()))
        if vl < best:                                   # chọn epoch CHỈ theo validation loss
            best, state = vl, {k: v.detach().clone() for k, v in model.state_dict().items()}
    train_s = time.time() - t0
    model.load_state_dict(state)
    t0 = time.time()
    pt = predict(model, X[te], y[te])
    infer_ms = (time.time() - t0) / len(te) * 1000
    pe = predict(model, *ext) if ext else np.zeros((0, len(CLASSES)))
    if ckpt:
        torch.save(state, ckpt)
    return dict(test_idx=te, prob=pt, hist=np.array(hist), ext_prob=pe, train_s=train_s, infer_ms=infer_ms,
                params=sum(p.numel() for p in model.parameters()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True, help="thư mục chứa 3 thư mục con theo tên lớp")
    ap.add_argument("--ext", help="(tùy chọn) bộ ảnh ngoài đồng để kiểm tra tổng quát hóa")
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--seeds", nargs="+", type=int, default=[0])
    ap.add_argument("--weights-dir")
    ap.add_argument("--out", default="runs")
    ap.add_argument("--threads", type=int)
    a = ap.parse_args()
    if a.threads:
        torch.set_num_threads(a.threads)
    os.makedirs(a.out, exist_ok=True)
    X, y, _ = load_folder(a.data)
    ext = None
    if a.ext:   # chỉ lấy ảnh gốc, bỏ ảnh tăng cường sẵn (aug_*) và bản copy
        ext = load_folder(a.ext, ["Bacterial Leaf Blight", "Brown Spot"], crop=False,
                          keep=lambda n: not n.startswith("aug") and "Copy" not in n)[:2]
    print("ảnh:", X.shape, np.bincount(y), "| ngoài đồng:", None if ext is None else np.bincount(ext[1]), flush=True)
    for seed in a.seeds:
        for name in a.models:
            for k, tr, va, te in folds(y, seed):
                tag = f"{name.replace('/', '-')}_s{seed}_f{k}"
                f = os.path.join(a.out, tag + ".npz")
                if os.path.exists(f):
                    continue
                r = run(name, X, y, tr, va, te, seed * 10 + k, a.weights_dir, ext,
                        os.path.join(a.out, tag + ".pt") if seed == 0 else None)
                np.savez(f, **r)
                print(f"{tag}: test acc {(r['prob'].argmax(1) == y[te]).mean():.3f}  {r['train_s']:.0f}s", flush=True)
