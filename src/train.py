"""Huấn luyện 5-fold cross-validation theo nhóm ảnh. Kết quả lưu vào runs/*.npz, trọng số vào runs/*.pt.

python train.py --out ../runs
python train.py --out ../runs_random --models ViT-S/16 --random-split       # đối chứng: chia ngẫu nhiên
python train.py --out ../runs_newsource --models ResNet-50 ViT-S/16 --hold-out iot   # thử trên một nguồn chưa từng thấy
"""
import argparse
import os
import time

import numpy as np
import torch
import torch.nn as nn
from sklearn.model_selection import StratifiedKFold

from data import CLASSES, EVAL_TF, EXTERNAL, FOLDS, TRAIN_TF, LeafSet, batches, folds, load_images, read_splits, scan
from models import MODELS, build, param_groups

EPOCHS = {"CNN": 40}          # CNN học từ đầu nên cần nhiều epoch hơn
DEFAULT_EPOCHS, BATCH = 20, 12
DEV = "cuda" if torch.cuda.is_available() else "cpu"
if getattr(torch.version, "hip", None) and os.name == "nt":
    torch.backends.cudnn.enabled = False      # ROCm trên Windows: MIOpen lỗi biên dịch, dùng phép tích chập gốc của PyTorch


@torch.no_grad()
def predict(model, X, y):
    model.eval()
    return torch.cat([model(b.to(DEV)).softmax(1).cpu() for b, _ in batches(LeafSet(X, y, EVAL_TF), 24)]).numpy()


def nll(p, y):
    return float(-np.log(p[np.arange(len(y)), y] + 1e-9).mean())


def run(name, X, y, tr, va, te, seed, weights_dir=None, ckpt=None, ext=None):
    torch.manual_seed(seed)
    np.random.seed(seed)
    model = build(name, len(CLASSES), weights_dir).to(DEV)
    epochs = EPOCHS.get(name, DEFAULT_EPOCHS)
    opt = torch.optim.AdamW(param_groups(name, model), weight_decay=0.05)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, epochs)
    n = np.bincount(y[tr], minlength=len(CLASSES))      # lớp ít ảnh có trọng số lớn hơn
    loss_fn = nn.CrossEntropyLoss(torch.tensor(len(tr) / (len(CLASSES) * n), dtype=torch.float32).to(DEV), label_smoothing=0.1)
    ds = LeafSet(X[tr], y[tr], TRAIN_TF)
    best, state, hist, t0 = np.inf, None, [], time.time()
    for ep in range(epochs):
        model.train()
        tot = hit = 0.0
        for xb, yb in batches(ds, BATCH, shuffle=True):
            xb, yb = xb.to(DEV), yb.to(DEV)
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
            best, state = vl, {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    train_s = time.time() - t0
    model.load_state_dict(state)
    pt = predict(model, X[te], y[te])
    if ckpt:
        torch.save(state, ckpt)
    more = dict(ext_prob=predict(model, *ext)) if ext else {}
    return dict(test_idx=te, prob=pt, **more, hist=np.array(hist), train_s=train_s, device=DEV,
                params=sum(p.numel() for p in model.parameters()))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--random-split", action="store_true",
                    help="chia ngẫu nhiên, bỏ qua nhóm ảnh gần giống (chỉ để đo mức accuracy bị thổi phồng)")
    ap.add_argument("--hold-out", help="để riêng một nguồn làm test, huấn luyện trên các nguồn còn lại (một lần, không 5-fold)")
    ap.add_argument("--models", nargs="+", default=MODELS, choices=MODELS)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--weights-dir")
    ap.add_argument("--out", default="../runs")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    paths, y, group, part, source = read_splits()
    X = load_images(paths)
    ext_files = scan([EXTERNAL])
    ext = load_images([p for p, _, _ in ext_files]), np.array([c for _, c, _ in ext_files])
    plan = list(folds(part))
    if a.random_split:
        for k, (_, te) in enumerate(StratifiedKFold(FOLDS, shuffle=True, random_state=0).split(X, y)):
            part[te] = k
        plan = list(folds(part))
    if a.hold_out:
        te = source == a.hold_out
        rest = ~te & ~np.isin(group, group[te])         # bỏ cả ảnh gần giống ảnh của nguồn để riêng
        plan = [(0, np.where(rest & (part != 1))[0], np.where(rest & (part == 1))[0], np.where(te)[0])]
    print("images:", X.shape, np.bincount(y), "|", DEV, flush=True)
    for name in a.models:
        for k, tr, va, te in plan:
            tag = f"{name.replace('/', '-')}_s{a.seed}_f{k}"
            f = os.path.join(a.out, tag + ".npz")
            if os.path.exists(f):
                continue
            r = run(name, X, y, tr, va, te, a.seed * 10 + k, a.weights_dir, os.path.join(a.out, tag + ".pt"), ext)
            np.savez(f, **r)
            print(f"{tag}: test acc {(r['prob'].argmax(1) == y[te]).mean():.3f}  {r['train_s']:.0f}s", flush=True)
