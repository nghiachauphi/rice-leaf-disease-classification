"""Tổng hợp kết quả 5-fold: chỉ số, confusion matrix, biểu đồ, danh sách dự đoán. Không cần ảnh gốc.

python evaluate.py --runs ../runs --random ../runs_random --new-source ../runs_newsource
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

from data import CLASSES, EXTERNAL, FOLDS, TRAIN_SOURCES, VI, read_splits, scan
from models import ENSEMBLE, MODELS, PARTS

COLORS = dict(zip(MODELS, ["#8a8a8a", "#2f6db3", "#2e7d32", "#c77700"]))
K = len(CLASSES)
plt.rcParams.update({"font.family": ["Times New Roman", "Liberation Serif", "DejaVu Serif"], "font.size": 12,
                     "axes.spines.top": False, "axes.spines.right": False})


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def load_runs(folder, model):
    rs = [np.load(f) for f in sorted(glob.glob(os.path.join(folder, model.replace("/", "-") + "_s0_f*.npz")))]
    assert len(rs) == FOLDS, (folder, model, len(rs))
    return rs


def pool(rs, n):
    """Gộp 5 vòng: mỗi ảnh được dự đoán đúng 1 lần, bởi mô hình chưa từng thấy nó."""
    P, fold = np.zeros((n, K)), np.zeros(n, int)
    for k, r in enumerate(rs):
        P[r["test_idx"]], fold[r["test_idx"]] = r["prob"], k
    assert np.allclose(P.sum(1), 1, atol=1e-3)
    return P, fold


def cluster_ci(ok, group, rounds=5000):
    """Khoảng tin cậy 95% bằng bootstrap theo nhóm ảnh, vì ảnh cùng một lá không độc lập với nhau."""
    ids = np.unique(group, return_inverse=True)[1]
    hit, size = np.bincount(ids, ok.astype(float)), np.bincount(ids)
    pick = np.random.default_rng(0).integers(0, len(size), (rounds, len(size)))
    return np.percentile(hit[pick].sum(1) / size[pick].sum(1), [2.5, 97.5]).tolist()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default="../runs")
    ap.add_argument("--new-source", help="thư mục kết quả của train.py --hold-out")
    ap.add_argument("--random", help="thư mục kết quả của train.py --random-split")
    ap.add_argument("--out", default="../results")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    save = lambda n: (plt.tight_layout(), plt.savefig(os.path.join(a.out, n), dpi=200), plt.close())
    paths, y, group, _, source = read_splits()
    n, res, prob, hist = len(y), {}, {}, {}
    for m in MODELS:
        rs = load_runs(a.runs, m)
        P, _ = pool(rs, n)
        pred = P.argmax(1)
        fold = [accuracy_score(y[r["test_idx"]], r["prob"].argmax(1)) for r in rs]
        pc = precision_recall_fscore_support(y, pred, labels=range(K), zero_division=0)
        ma = precision_recall_fscore_support(y, pred, average="macro", zero_division=0)
        res[m] = dict(acc=accuracy_score(y, pred), ci=cluster_ci(pred == y, group), correct=int((pred == y).sum()), fold=fold,
                      fold_std=float(np.std(fold, ddof=1)), precision=ma[0], recall=ma[1], f1=ma[2],
                      auc=np.mean([roc_auc_score(y[r["test_idx"]], r["prob"] / r["prob"].sum(1, keepdims=True), multi_class="ovr")
                                   for r in rs]),
                      per_class=dict(precision=pc[0].tolist(), recall=pc[1].tolist(), f1=pc[2].tolist()),
                      cm=confusion_matrix(y, pred, labels=range(K)).tolist(),
                      params=int(rs[0]["params"]), train_s=float(np.mean([r["train_s"] for r in rs])))
        prob[m], hist[m] = P, np.mean([r["hist"] for r in rs], 0)
    # kiểm định McNemar chính xác giữa từng cặp mô hình
    mc = {}
    for i, m1 in enumerate(MODELS):
        for m2 in MODELS[i + 1:]:
            c1, c2 = prob[m1].argmax(1) == y, prob[m2].argmax(1) == y
            b, c = int((c1 & ~c2).sum()), int((~c1 & c2).sum())
            mc[f"{m1} vs {m2}"] = dict(only_first=b, only_second=c, p=binomtest(b, b + c).pvalue if b + c else 1.0)
    out = dict(n=n, groups=int(group.max() + 1), counts=np.bincount(y).tolist(), models=res, mcnemar=mc,
               wrong_by_all_pretrained=[paths[i] for i in range(n) if all(prob[m][i].argmax() != y[i] for m in MODELS[1:])])
    # gộp hai mô hình tốt nhất, và mức đáng tin khi chúng đồng ý hoặc bất đồng
    P = np.mean([prob[m] for m in PARTS], 0)
    pred, picks = P.argmax(1), np.array([prob[m].argmax(1) for m in PARTS])
    ok, same = pred == y, picks[0] == picks[1]
    pc = precision_recall_fscore_support(y, pred, labels=range(K), zero_division=0)
    ma = precision_recall_fscore_support(y, pred, average="macro", zero_division=0)
    best = max(PARTS, key=lambda m: res[m]["acc"])                         # so với mô hình đơn tốt nhất
    alone = prob[best].argmax(1) == y
    b, c = int((ok & ~alone).sum()), int((~ok & alone).sum())
    out["ensemble"] = dict(
        acc=ok.mean(), ci=cluster_ci(ok, group), correct=int(ok.sum()), precision=ma[0], recall=ma[1], f1=ma[2],
        auc=np.mean([roc_auc_score(y[i], P[i] / P[i].sum(1, keepdims=True), multi_class="ovr")
                     for i in (r["test_idx"] for r in load_runs(a.runs, PARTS[0]))]),
        per_class=dict(precision=pc[0].tolist(), recall=pc[1].tolist(), f1=pc[2].tolist()),
        params=sum(res[m]["params"] for m in PARTS), best_single=best, p_vs_best=binomtest(b, b + c).pvalue,
        agree=dict(n=int(same.sum()), correct=int(ok[same].sum())),
        disagree=dict(n=int((~same).sum()), correct=int(ok[~same].sum()), either=int((picks == y).any(0)[~same].sum())))
    prob[ENSEMBLE] = P
    recall = lambda ok, t: {CLASSES[c]: [int(ok[t == c].sum()), int((t == c).sum())] for c in np.unique(t)}
    out["sources"] = {s: dict(n=int((source == s).sum()), counts=np.bincount(y[source == s], minlength=K).tolist(),
                              acc={m: float((prob[m].argmax(1) == y)[source == s].mean()) for m in prob},
                              recall=recall(ok[source == s], y[source == s])) for s in TRAIN_SOURCES}
    # bộ ngoài, không dùng để huấn luyện: trung bình 5 vòng, và riêng vòng 1 (mô hình dùng trong ứng dụng)
    t = np.array([c for _, c, _ in scan([EXTERNAL])])
    ext = {m: np.stack([r["ext_prob"] for r in load_runs(a.runs, m)]) for m in MODELS}
    ext[ENSEMBLE] = np.mean([ext[m] for m in PARTS], 0)
    out["external"] = {m: dict(acc=float((e.argmax(2) == t).mean()), app=recall(e[0].argmax(1) == t, t)) for m, e in ext.items()}
    if a.new_source:
        rs = [np.load(os.path.join(a.new_source, m.replace("/", "-") + "_s0_f0.npz")) for m in PARTS]
        i, e = rs[0]["test_idx"], np.mean([r["prob"] for r in rs], 0)
        out["new_source"] = dict(source=str(source[i][0]), n=len(i), acc=float((e.argmax(1) == y[i]).mean()),
                                 recall=recall(e.argmax(1) == y[i], y[i]), cm=confusion_matrix(y[i], e.argmax(1), labels=range(K)).tolist())
        # mô hình trước khi thêm ba nguồn mới: chỉ học từ Kaggle, dự đoán trên cùng các ảnh
        old, out["kaggle_only"] = np.load(os.path.join(a.new_source, "kaggle_only.npz")), {}
        for part, i in (("new_source", old["new_idx"]), ("kaggle", old["kaggle_idx"])):
            ok = old["new_prob" if part == "new_source" else "kaggle_prob"].mean(0).argmax(1) == y[i]
            out["kaggle_only"][part] = dict(n=len(i), acc=float(ok.mean()), recall=recall(ok, y[i]))
    if a.random:
        out["random_split"] = {}
        for m in MODELS:
            if glob.glob(os.path.join(a.random, m.replace("/", "-") + "_s0_f*.npz")):
                pred = pool(load_runs(a.random, m), n)[0].argmax(1)
                out["random_split"][m] = dict(acc=accuracy_score(y, pred), f1=precision_recall_fscore_support(
                    y, pred, average="macro", zero_division=0)[2])
    with open(os.path.join(a.out, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    with open(os.path.join(a.out, "predictions.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["image", "source", "true"] + MODELS + [ENSEMBLE])
        for i in range(n):
            w.writerow([paths[i], source[i], CLASSES[y[i]]] + [f"{CLASSES[prob[m][i].argmax()]} ({prob[m][i].max():.2f})" for m in MODELS + [ENSEMBLE]])

    fig, ax = plt.subplots(2, 2, figsize=(11, 10))
    for k, m in enumerate(MODELS):
        C, x = np.array(res[m]["cm"]), ax.flat[k]
        R = C / C.sum(1, keepdims=True)
        x.imshow(R, cmap="Greens", vmin=0, vmax=1)
        for i in range(K):
            for j in range(K):
                x.text(j, i, C[i, j], ha="center", va="center", fontsize=13, color="white" if R[i, j] > 0.55 else "black")
        x.set(xticks=range(K), yticks=range(K), xlabel="Dự đoán", ylabel="Thực tế",
              title=f"{m}  ({res[m]['acc']*100:.1f}%)".replace(".", ","))
        x.set_xticklabels(VI, rotation=30, ha="right")
        x.set_yticklabels(VI)
        x.spines[:].set_visible(False)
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

    fig, ax = plt.subplots(figsize=(12, 4.2))
    for k, m in enumerate(MODELS):
        v = res[m]["per_class"]["f1"]
        b = ax.bar(np.arange(K) + (k - 1.5) * 0.21, v, 0.2, color=COLORS[m], label=m)
        ax.bar_label(b, [f"{q:.2f}".replace(".", ",") for q in v], fontsize=9)
    ax.set(xticks=range(K), xticklabels=VI, ylabel="F1-score", ylim=(0, 1.1))
    ax.legend(frameon=False, ncol=4, loc="upper center", bbox_to_anchor=(0.5, 1.18))
    save("f1.png")
    for m in MODELS:
        r = res[m]
        print(f"{m:16s} acc {r['acc']:.4f} CI {r['ci'][0]:.3f}-{r['ci'][1]:.3f} sd {r['fold_std']:.3f} P {r['precision']:.4f} "
              f"R {r['recall']:.4f} F1 {r['f1']:.4f} AUC {r['auc']:.4f} {r['params']/1e6:.2f}M {r['train_s']:.0f}s folds {np.round(r['fold'],3)}")
        print("   F1", np.round(r["per_class"]["f1"], 3), "cm", r["cm"])
    print(json.dumps(mc, indent=0), "\nrandom split:", out.get("random_split"), "\nwrong by all pretrained:", len(out["wrong_by_all_pretrained"]))


if __name__ == "__main__":
    main()
