"""Tổng hợp kết quả 5-fold: chỉ số, confusion matrix, biểu đồ, danh sách ảnh sai.

python evaluate.py --data ../dataset --runs ../runs --out ../results
"""
import argparse
import csv
import glob
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import binomtest
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support, roc_auc_score

from data import CLASSES, load_folder
from models import MODELS

VI = ["Bạc lá", "Đốm nâu", "Than lá"]
COLORS = dict(zip(MODELS, ["#8a8a8a", "#2f6db3", "#2e7d32", "#c77700"]))
plt.rcParams.update({"font.family": ["Liberation Serif", "DejaVu Serif"], "font.size": 12,
                     "axes.spines.top": False, "axes.spines.right": False})


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--runs", default="../runs")
    ap.add_argument("--out", default="../results")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    save = lambda n: (plt.tight_layout(), plt.savefig(os.path.join(a.out, n), dpi=200), plt.close())
    X, y, paths = load_folder(a.data)
    n, res, prob, hist = len(y), {}, {}, {}
    ext_y = np.r_[np.zeros(89, int), np.ones(141, int)]
    for m in MODELS:
        rs = [np.load(f) for f in sorted(glob.glob(os.path.join(a.runs, m.replace("/", "-") + "_s0_f*.npz")))]
        assert len(rs) == 5, m
        P = np.zeros((n, len(CLASSES)))
        for r in rs:
            P[r["test_idx"]] = r["prob"]          # mỗi ảnh được dự đoán đúng 1 lần, bởi mô hình chưa từng thấy nó
        pred = P.argmax(1)
        fold = [accuracy_score(y[r["test_idx"]], r["prob"].argmax(1)) for r in rs]
        pc = precision_recall_fscore_support(y, pred, labels=range(len(CLASSES)), zero_division=0)
        ma = precision_recall_fscore_support(y, pred, average="macro", zero_division=0)
        res[m] = dict(acc=accuracy_score(y, pred), ci=wilson((pred == y).sum(), n), fold=fold,
                      fold_std=float(np.std(fold, ddof=1)), precision=ma[0], recall=ma[1], f1=ma[2],
                      auc=np.mean([roc_auc_score(y[r["test_idx"]], r["prob"], multi_class="ovr") for r in rs]),
                      per_class=dict(precision=pc[0].tolist(), recall=pc[1].tolist(), f1=pc[2].tolist()),
                      cm=confusion_matrix(y, pred).tolist(), wrong=[paths[i] for i in np.where(pred != y)[0]],
                      params=int(rs[0]["params"]), train_s=float(np.mean([r["train_s"] for r in rs])),
                      infer_ms=float(np.mean([r["infer_ms"] for r in rs])))
        E = np.mean([r["ext_prob"] for r in rs], 0)
        if len(E):
            e = E.argmax(1)
            res[m]["ext"] = dict(acc=accuracy_score(ext_y, e), mean_single=float(np.mean(
                [(r["ext_prob"].argmax(1) == ext_y).mean() for r in rs])),
                cm=confusion_matrix(ext_y, e, labels=range(3))[:2].tolist())
        prob[m], hist[m] = P, np.mean([r["hist"] for r in rs], 0)
    # kiểm định McNemar chính xác giữa từng cặp mô hình
    mc = {}
    for i, m1 in enumerate(MODELS):
        for m2 in MODELS[i + 1:]:
            c1, c2 = prob[m1].argmax(1) == y, prob[m2].argmax(1) == y
            b, c = int((c1 & ~c2).sum()), int((~c1 & c2).sum())
            mc[f"{m1} vs {m2}"] = dict(only_first=b, only_second=c, p=binomtest(b, b + c).pvalue if b + c else 1.0)
    allw = [paths[i] for i in range(n) if all(prob[m][i].argmax() != y[i] for m in MODELS[1:])]
    json.dump(dict(models=res, mcnemar=mc, wrong_by_all_pretrained=allw),
              open(os.path.join(a.out, "metrics.json"), "w"), indent=1, ensure_ascii=False)
    with open(os.path.join(a.out, "predictions.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["image", "true"] + MODELS)
        for i in range(n):
            w.writerow([paths[i], CLASSES[y[i]]] + [f"{CLASSES[prob[m][i].argmax()]} ({prob[m][i].max():.2f})" for m in MODELS])

    fig, ax = plt.subplots(1, 4, figsize=(13, 3.7))
    for k, m in enumerate(MODELS):
        C = np.array(res[m]["cm"])
        ax[k].imshow(C, cmap="Greens", vmin=0, vmax=40)
        for i in range(3):
            for j in range(3):
                ax[k].text(j, i, C[i, j], ha="center", va="center", fontsize=15, color="white" if C[i, j] > 22 else "black")
        ax[k].set(xticks=range(3), yticks=range(3), xticklabels=VI, yticklabels=VI if k == 0 else [], xlabel="Dự đoán",
                  title=f"{m}  ({res[m]['acc']*100:.1f}%)".replace(".", ","))
        ax[k].spines[:].set_visible(False)
    ax[0].set_ylabel("Thực tế")
    save("confusion.png")

    fig, ax = plt.subplots(1, 2, figsize=(11, 3.8))
    for m in MODELS:
        h = hist[m]
        t = np.linspace(100 / len(h), 100, len(h))
        ax[0].plot(t, h[:, 2], color=COLORS[m], label=f"{m} ({len(h)} epoch)", lw=2)
        ax[1].plot(t, h[:, 3] * 100, color=COLORS[m], lw=2)
    ax[0].set(xlabel="Tiến độ huấn luyện (%)", ylabel="Validation loss")
    ax[1].set(xlabel="Tiến độ huấn luyện (%)", ylabel="Validation accuracy (%)", ylim=(0, 102))
    ax[0].legend(frameon=False)
    save("curves.png")

    fig, ax = plt.subplots(figsize=(9, 3.8))
    for k, m in enumerate(MODELS):
        v = res[m]["per_class"]["f1"]
        b = ax.bar(np.arange(3) + (k - 1.5) * 0.2, v, 0.19, color=COLORS[m], label=m)
        ax.bar_label(b, [f"{q:.2f}".replace(".", ",") for q in v], fontsize=10)
    ax.set(xticks=range(3), xticklabels=VI, ylabel="F1-score", ylim=(0, 1.1))
    ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.2))
    save("f1.png")
    for m in MODELS:
        r = res[m]
        print(f"{m:16s} acc {r['acc']:.4f} CI {r['ci'][0]:.3f}-{r['ci'][1]:.3f} sd {r['fold_std']:.3f} P {r['precision']:.4f} "
              f"R {r['recall']:.4f} F1 {r['f1']:.4f} AUC {r['auc']:.4f} cm {r['cm']} {r['params']/1e6:.2f}M {r['train_s']:.0f}s "
              f"{r['infer_ms']:.0f}ms ext {r.get('ext')} folds {np.round(r['fold'],3)}")
        print("   F1", np.round(r["per_class"]["f1"], 3), "R", np.round(r["per_class"]["recall"], 3), "P", np.round(r["per_class"]["precision"], 3))
    print(json.dumps(mc, indent=0), "\nsai ở cả 3 mô hình pretrained:", allw)


if __name__ == "__main__":
    main()
