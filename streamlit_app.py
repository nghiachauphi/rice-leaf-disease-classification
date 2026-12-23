"""Giao diện web phân loại bệnh trên lá lúa.

streamlit run streamlit_app.py
"""
import json
import sys
import time
from pathlib import Path

import altair as alt
import cv2
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from analysis import (BLUR, BRIGHT, DARK, SMALL, WHITE_BORDER, entropy, flips, lesions,  # noqa: E402
                      occlusion, probs, quality)
from data import CLASSES, SIZE, crop_leaf  # noqa: E402
from gradcam import LAYER, gradcam, load, overlay  # noqa: E402
from models import MODELS  # noqa: E402

NAMES = ["Bạc lá", "Đốm nâu", "Than lá"]
VI = dict(zip(CLASSES, NAMES))
EN = dict(zip(NAMES, CLASSES))
INFO = {
    "Bạc lá": dict(
        cause="Vi khuẩn *Xanthomonas oryzae* pv. *oryzae*",
        signs="Vết bệnh dạng sọc dài, màu vàng đến trắng xám, thường bắt đầu từ mép hoặc chóp lá.",
        risk="Mưa gió, ruộng ngập, lá bị xây xát, bón thừa đạm.",
        care="Dùng giống kháng, bón đạm cân đối, tiêu nước hợp lý, vệ sinh tàn dư và cỏ dại."),
    "Đốm nâu": dict(
        cause="Nấm *Bipolaris oryzae*",
        signs="Đốm tròn hoặc bầu dục màu nâu, tâm có thể xám, thường có quầng vàng.",
        risk="Đất nghèo dinh dưỡng, thiếu kali hoặc silic, khô hạn, hạt giống nhiễm bệnh.",
        care="Dùng hạt giống sạch hoặc đã xử lý, bón phân cân đối, bổ sung kali, giữ đủ nước."),
    "Than lá": dict(
        cause="Nấm *Entyloma oryzae*",
        signs="Nhiều đốm nhỏ màu đen, hơi nổi, hình góc cạnh, rải rác trên phiến lá.",
        risk="Bón thừa đạm; bệnh thường xuất hiện cuối vụ và ít gây hại nặng.",
        care="Bón đạm cân đối, dọn tàn dư lá bệnh, dùng giống ít nhiễm."),
}
WEIGHTS, RESULTS, SAMPLES = ROOT / "weights", ROOT / "results", ROOT / "samples"
GREEN = "#2e7d32"


def slug(name):
    return name.replace("/", "-")


def num(v, digits=1):
    return f"{v:.{digits}f}".replace(".", ",")


def pct(v, digits=1):
    return num(v * 100, digits) + "%"


# ---------- nạp dữ liệu và tính toán ----------
@st.cache_resource(max_entries=len(MODELS), show_spinner="Đang nạp mô hình...")
def get_model(name):
    return load(name, WEIGHTS / f"{slug(name)}.pt")


@st.cache_data
def get_metrics():
    return json.loads((RESULTS / "metrics.json").read_text(encoding="utf-8"))


@st.cache_data
def get_predictions():
    """Bảng dài: ảnh, mô hình, nhãn thật, dự đoán, độ tin cậy, đúng/sai (từ 5-fold cross-validation)."""
    df = pd.read_csv(RESULTS / "predictions.csv", encoding="utf-8-sig")
    df = df.melt(["image", "true"], var_name="model", value_name="raw")
    part = df.pop("raw").str.extract(r"^(.*) \(([\d.]+)\)$")
    df["pred"], df["conf"] = part[0].map(VI), part[1].astype(float)
    df["true"] = df["true"].map(VI)
    df["ok"] = df["pred"] == df["true"]
    return df


def reliability(name, conf):
    """Trong cross-validation, các dự đoán có độ tin cậy cùng khoảng đúng bao nhiêu?"""
    lo, hi = next(b for b in [(0.8, 1.01), (0.6, 0.8), (0, 0.6)] if conf >= b[0])
    d = get_predictions().query("model == @name and conf >= @lo and conf < @hi")
    label = "từ 80%" if lo == 0.8 else "60–80%" if lo else "dưới 60%"
    return label, int(d["ok"].sum()), len(d)


@st.cache_data(max_entries=32, show_spinner=False)
def prepare(raw, crop):
    """Tiền xử lý giống src/predict.py, kèm chỉ số chất lượng và vùng tổn thương. None nếu ảnh hỏng."""
    img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR) if raw else None
    if img is None:
        return None
    x = cv2.resize(crop_leaf(img) if crop else img, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
    q = quality(img)
    k = min(1, 720 / img.shape[1], 380 / img.shape[0])      # giới hạn cỡ ảnh xem trước
    view = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if min(img.shape[:2]) * k >= 1 else img
    return dict(view=cv2.cvtColor(view, cv2.COLOR_BGR2RGB), x=cv2.cvtColor(x, cv2.COLOR_BGR2RGB), q=q,
                lesion=lesions(img) if q["white_border"] >= WHITE_BORDER else None)


@st.cache_data(max_entries=64, show_spinner="Đang phân tích ảnh...")
def classify(name, x):
    """Xác suất trên ảnh gốc, xác suất trên 4 bản lật và thời gian suy luận (ms) của ảnh gốc."""
    model = get_model(name)
    probs(model, [x])                       # chạy nháp để lần đo sau không tính thời gian khởi động
    t0 = time.perf_counter()
    p = probs(model, [x])[0]
    ms = (time.perf_counter() - t0) * 1000
    return p, probs(model, flips(x)), ms


@st.cache_data(max_entries=16, show_spinner="Đang tính Grad-CAM...")
def explain_cam(name, x):
    return overlay(x, gradcam(name, get_model(name), x)[0])


@st.cache_data(max_entries=16, show_spinner="Đang che từng vùng ảnh và đo lại (49 lần)...")
def explain_occlusion(name, x, k):
    heat, drop = occlusion(get_model(name), x, k)
    return overlay(x, heat), drop


# ---------- trang dự đoán ----------
def choose_image():
    samples = sorted(SAMPLES.glob("*.jpg"))
    sources = ["Tải ảnh lên", "Chụp ảnh"] + (["Ảnh mẫu"] if samples else [])
    source = st.segmented_control("Nguồn ảnh", sources, default=sources[-1]) or sources[-1]
    if source == "Ảnh mẫu":
        return st.selectbox("Ảnh mẫu", samples, format_func=lambda p: VI.get(p.stem, p.stem) + f" ({p.stem})").read_bytes()
    f = (st.file_uploader("Ảnh lá lúa", type=["jpg", "jpeg", "png"]) if source == "Tải ảnh lên"
         else st.camera_input("Chụp một lá lúa trên nền trắng"))
    return f.getvalue() if f else None


def quality_table(q):
    small = min(q["width"], q["height"]) < SMALL
    light = "Quá tối" if q["brightness"] < DARK else "Quá sáng" if q["brightness"] > BRIGHT else "Đạt"
    return pd.DataFrame([
        ("Kích thước", f"{q['width']} × {q['height']} px", f"cạnh ngắn ≥ {SMALL} px", "Nhỏ" if small else "Đạt"),
        ("Độ nét (phương sai Laplacian)", num(q["sharpness"], 0), f"≥ {BLUR}", "Mờ" if q["sharpness"] < BLUR else "Đạt"),
        ("Độ sáng trung bình (0–255)", num(q["brightness"], 0), f"{DARK}–{BRIGHT}", light),
        ("Viền ảnh màu trắng", pct(q["white_border"], 0), f"≥ {WHITE_BORDER * 100:.0f}%",
         "Đạt" if q["white_border"] >= WHITE_BORDER else "Khác dữ liệu huấn luyện"),
    ], columns=["Chỉ số", "Giá trị", "Mức phù hợp", "Đánh giá"])


def tab_image(d):
    a, b = st.columns([1, 2], gap="large")
    a.image(d["x"], caption=f"Ảnh đưa vào mô hình ({SIZE}×{SIZE})", width="stretch")
    with b:
        st.markdown("**Chất lượng ảnh**")
        st.dataframe(quality_table(d["q"]), hide_index=True)
        st.markdown("**Vùng tổn thương (ước tính theo màu)**")
        if d["lesion"] is None:
            st.caption("Không ước tính được vì ảnh không có nền trắng để tách phiến lá.")
        else:
            img, area, count = d["lesion"]
            c1, c2 = st.columns(2)
            c1.metric("Diện tích tổn thương", pct(area), border=True)
            c2.metric("Số vết phát hiện", count, border=True)
            st.image(img, caption="Viền xanh: phiến lá. Đỏ: vùng không còn màu xanh.", width="stretch")
            st.caption("Tính bằng ngưỡng màu, không phải do mô hình học sâu. Có thể sót vết mờ hoặc tính nhầm mép lá khô.")


def tab_compare(available, x, metrics):
    st.caption("Chạy cùng một ảnh qua các mô hình. Kết quả đáng tin hơn khi các mô hình đồng ý với nhau.")
    if not st.toggle("Chạy tất cả mô hình", value=False, help="Lần đầu cần thêm vài giây để nạp mô hình."):
        return
    rows, votes = [], []
    for m in available:
        p, _, ms = classify(m, x)
        votes.append(NAMES[int(p.argmax())])
        rows.append({"Mô hình": m, "Dự đoán": f"{votes[-1]} ({EN[votes[-1]]})", **{n: float(v) * 100 for n, v in zip(NAMES, p)},
                     "Thời gian (ms)": round(ms), "Accuracy 5-fold": metrics[m]["acc"] * 100})
    top = max(NAMES, key=votes.count)
    st.metric("Đồng thuận", f"{votes.count(top)}/{len(votes)} mô hình", f"{top} ({EN[top]})", delta_color="off", delta_arrow="off")
    bar = {n: st.column_config.ProgressColumn(n, format="%.1f%%", min_value=0, max_value=100) for n in NAMES}
    st.dataframe(pd.DataFrame(rows), hide_index=True,
                 column_config={**bar, "Accuracy 5-fold": st.column_config.NumberColumn(format="%.1f%%")})


def tab_explain(name, x, k):
    st.caption("Vùng đỏ là vùng ảnh hưởng nhiều nhất đến dự đoán. Nếu vùng đỏ nằm ngoài vết bệnh, nên nghi ngờ kết quả.")
    c1, c2, c3 = st.columns(3)
    c1.image(x, caption="Ảnh đưa vào mô hình", width="stretch")
    with c2:
        if name in LAYER:
            st.image(explain_cam(name, x), caption="Grad-CAM", width="stretch")
        else:
            st.info("Grad-CAM trong dự án không hỗ trợ ViT. Hãy dùng bản đồ che ảnh bên cạnh.")
    with c3:
        if st.toggle("Bản đồ che ảnh (occlusion)", key="occ", help="Che từng ô 32×32 và đo xác suất giảm bao nhiêu."):
            img, drop = explain_occlusion(name, x, k)
            st.image(img, caption=f"Che ô quan trọng nhất làm xác suất giảm {num(drop * 100)} điểm %", width="stretch")


def tab_disease(top):
    for col, n in zip(st.columns(3), NAMES):
        with col.container(border=True, height="stretch"):
            st.markdown(f"**{n}** ({EN[n]})" + (" :green-badge[Dự đoán]" if n == top else ""))
            i = INFO[n]
            st.markdown(f"**Tác nhân:** {i['cause']}\n\n**Dấu hiệu:** {i['signs']}\n\n"
                        f"**Điều kiện thuận lợi:** {i['risk']}\n\n**Phòng trừ chung:** {i['care']}")
    st.caption("Thông tin tham khảo chung. Hãy hỏi cán bộ kỹ thuật địa phương trước khi dùng thuốc.")


def report(name, crop, d, p, tta, ms, top):
    q, rows = d["q"], [("Mô hình", name), ("Cắt nền", "Có" if crop else "Không"), ("Dự đoán", top),
                           ("Tên tiếng Anh", EN[top])]
    rows += [(f"Xác suất {n} - {EN[n]} (%)", num(float(v) * 100, 2)) for n, v in zip(NAMES, p)]
    s = np.sort(p)[::-1]
    rows += [("Chênh lệch hạng 1 và 2 (điểm %)", num(float(s[0] - s[1]) * 100, 2)),
             ("Entropy chuẩn hóa", num(entropy(p), 3)),
             ("Số bản lật cùng dự đoán", f"{int((tta.argmax(1) == p.argmax()).sum())} trên {len(tta)}"),
             ("Thời gian suy luận (ms)", num(ms)), ("Rộng (px)", q["width"]), ("Cao (px)", q["height"]),
             ("Độ nét", num(q["sharpness"])), ("Độ sáng", num(q["brightness"])),
             ("Viền trắng (%)", num(q["white_border"] * 100))]
    if d["lesion"]:
        rows += [("Diện tích tổn thương ước tính (%)", num(d["lesion"][1] * 100, 2)), ("Số vết ước tính", d["lesion"][2])]
    return pd.DataFrame(rows, columns=["Thông số", "Giá trị"]).to_csv(index=False, sep=";").encode("utf-8-sig")


def page_predict():
    st.title("Phân loại bệnh trên lá lúa")
    st.caption("Nhận dạng bệnh bạc lá, đốm nâu và than lá từ ảnh một lá lúa.")
    available = [m for m in MODELS if (WEIGHTS / f"{slug(m)}.pt").exists()]
    if not available:
        st.error("Chưa có trọng số trong thư mục weights/. Hãy chạy src/export_weights.py (xem README).")
        return
    metrics = get_metrics()["models"]
    best = max(available, key=lambda m: metrics[m]["acc"])
    with st.sidebar:
        name = st.selectbox("Mô hình", available, index=available.index(best),
                            format_func=lambda m: f"{m} (5-fold: {pct(metrics[m]['acc'])})")
        crop = st.toggle("Cắt nền theo phiến lá", value=True,
                         help="Nên bật với ảnh nền trắng, giống dữ liệu huấn luyện.")
        r = metrics[name]
        st.caption(f"{num(r['params'] / 1e6, 2)} triệu tham số · Macro F1 {pct(r['f1'])} · AUC {num(r['auc'], 3)}")

    left, right = st.columns([5, 6], gap="large")
    with left:
        raw = choose_image()
    if raw is None:
        right.info("Chọn một ảnh để bắt đầu phân tích. Kết quả tốt nhất khi đặt một lá trên nền trắng, đủ sáng.")
        return
    d = prepare(raw, crop)
    if d is None:
        st.error("Không đọc được ảnh. Hãy thử file JPG hoặc PNG khác.")
        return
    left.image(d["view"], caption="Ảnh gốc")

    p, tta, ms = classify(name, d["x"])
    k = int(p.argmax())
    top, order, conf = NAMES[k], p.argsort()[::-1], float(p.max())
    field = d["q"]["white_border"] < WHITE_BORDER
    same = int((tta.argmax(1) == k).sum())
    with right.container(border=True):
        st.markdown("Kết quả dự đoán")
        badge = (":orange-badge[:material/warning: Ảnh khác dữ liệu huấn luyện]" if field else
                 ":orange-badge[:material/help: Chưa chắc chắn]" if conf < 0.6 or same < len(tta) else
                 ":green-badge[:material/check: Dự đoán ổn định]")
        st.markdown(f"## {top}\n#### {EN[top]}\n{badge}")
        for i in order:
            st.progress(float(np.clip(p[i], 0, 1)), text=f"{NAMES[i]} ({CLASSES[i]}): **{pct(float(p[i]))}**")
        if field:
            ext = metrics[name].get("ext")
            st.warning("Ảnh không có nền trắng nên kết quả này không đáng tin cậy."
                       + (f" Trên 230 ảnh ngoài đồng, {name} chỉ đúng {pct(ext['acc'])}." if ext else ""))
        else:
            label, ok, n = reliability(name, conf)
            st.caption(f"Trong 5-fold cross-validation, {name} đúng {ok}/{n} ảnh có xác suất {label}.")

    cols = st.columns(4)
    cols[0].metric("Xác suất cao nhất", pct(conf), border=True)
    cols[1].metric("Chênh lệch hạng 1 và 2", f"{num(float(p[order[0]] - p[order[1]]) * 100)} điểm", border=True,
                   help="Càng nhỏ thì mô hình càng phân vân giữa hai bệnh.")
    cols[2].metric("Độ bất định (entropy)", num(entropy(p), 2), border=True,
                   help="0: chắc chắn hoàn toàn. 1: ba bệnh có xác suất ngang nhau.")
    cols[3].metric("Ổn định khi lật ảnh", f"{same}/{len(tta)}", border=True,
                   help="Số bản (ảnh gốc, lật ngang, lật dọc, lật cả hai) cho cùng dự đoán.")

    t1, t2, t3, t4 = st.tabs(["Phân tích ảnh", "So sánh mô hình", "Giải thích dự đoán", "Thông tin bệnh"])
    with t1:
        tab_image(d)
    with t2:
        tab_compare(available, d["x"], metrics)
    with t3:
        tab_explain(name, d["x"], k)
    with t4:
        tab_disease(top)

    st.download_button("Tải báo cáo phân tích (CSV)", report(name, crop, d, p, tta, ms, top),
                       "phan_tich_la_lua.csv", "text/csv", icon=":material/download:", on_click="ignore")
    st.caption(f"Thời gian suy luận: {num(ms, 0)} ms. Mô hình chỉ biết 3 bệnh và không có lớp lá khỏe, nên ảnh nào cũng "
               "được gán vào một trong ba bệnh. Kết quả chỉ để tham khảo, không thay cho chẩn đoán của cán bộ kỹ thuật.")


# ---------- trang kết quả ----------
def chart_accuracy(models):
    df = pd.DataFrame([dict(model=m, acc=r["acc"], lo=r["ci"][0], hi=r["ci"][1], text=pct(r["acc"]))
                       for m, r in models.items()])
    tip = [alt.Tooltip("model", title="Mô hình"), alt.Tooltip("acc", title="Accuracy", format=".1%"),
           alt.Tooltip("lo", title="Cận dưới 95%", format=".1%"), alt.Tooltip("hi", title="Cận trên 95%", format=".1%")]
    title = "Accuracy và khoảng tin cậy 95%"
    y = alt.Y("model:N", sort=sorted(models, key=lambda m: -models[m]["acc"]), title=None)
    scale = alt.Scale(domain=[0.6, 1])
    x = alt.X("acc:Q", title=title, scale=scale, axis=alt.Axis(format="%"))
    base = alt.Chart(df)
    return (base.mark_rule(strokeWidth=2, color=GREEN, opacity=0.5).encode(y=y, x=alt.X("lo:Q", title=title, scale=scale), x2="hi:Q", tooltip=tip)
            + base.mark_circle(size=130, color=GREEN, opacity=1).encode(y=y, x=x, tooltip=tip)
            + base.mark_text(dy=-14, fontSize=13, color="#6b7280").encode(y=y, x=x, text="text")).properties(height=230)


def chart_confusion(cm):
    df = pd.DataFrame([dict(true=NAMES[i], pred=NAMES[j], n=cm[i][j]) for i in range(3) for j in range(3)])
    base = alt.Chart(df).encode(
        x=alt.X("pred:N", sort=NAMES, title="Dự đoán", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("true:N", sort=NAMES, title="Thực tế"),
        tooltip=[alt.Tooltip("true", title="Thực tế"), alt.Tooltip("pred", title="Dự đoán"), alt.Tooltip("n", title="Số ảnh")])
    return (base.mark_rect(cornerRadius=4, stroke="white", strokeWidth=2).encode(
                color=alt.Color("n:Q", scale=alt.Scale(range=["#edf5ee", "#1b5e20"], domain=[0, 40]), legend=None))
            + base.mark_text(fontSize=18).encode(
                text="n:Q", color=alt.condition("datum.n > 18", alt.value("white"), alt.value("#1f2a1f")))).properties(height=300)


def show(file, caption=None):
    if (RESULTS / file).exists():
        st.image(str(RESULTS / file), caption=caption, width="stretch")


def page_results():
    st.title("Kết quả thực nghiệm")
    st.caption("5-fold cross-validation trên 120 ảnh Rice Leaf Diseases (UCI), mỗi lớp 40 ảnh.")
    data = get_metrics()
    models = data["models"]
    names = list(models)
    best = max(names, key=lambda m: models[m]["acc"])
    b = models[best]
    for col, (label, value) in zip(st.columns(4), [("Mô hình tốt nhất", best), ("Accuracy", pct(b["acc"])),
                                                   ("Macro F1", pct(b["f1"])), ("AUC", num(b["auc"], 3))]):
        col.metric(label, value, border=True)

    t1, t2, t3, t4, t5 = st.tabs(["So sánh mô hình", "Theo từng bệnh", "Huấn luyện", "Phân tích lỗi", "Ảnh ngoài đồng"])
    with t1:
        st.altair_chart(chart_accuracy(models), width="stretch")
        st.dataframe(pd.DataFrame([{
            "Mô hình": m, "Accuracy": pct(r["acc"]), "Khoảng tin cậy 95%": f"{pct(r['ci'][0])} – {pct(r['ci'][1])}",
            "Độ lệch chuẩn giữa các vòng": pct(r["fold_std"]), "Precision": pct(r["precision"]), "Recall": pct(r["recall"]),
            "Macro F1": pct(r["f1"]), "AUC": num(r["auc"], 3), "Tham số (triệu)": num(r["params"] / 1e6, 2),
            "Huấn luyện (giây/vòng)": num(r["train_s"], 0), "Suy luận (ms/ảnh)": num(r["infer_ms"], 0)}
            for m, r in models.items()]), hide_index=True)
        st.markdown("**Kiểm định McNemar giữa từng cặp mô hình**")
        st.dataframe(pd.DataFrame([{
            "Cặp mô hình": pair, "Chỉ mô hình đầu đúng": r["only_first"], "Chỉ mô hình sau đúng": r["only_second"],
            "p-value": num(r["p"], 4), "Khác biệt ở mức 5%": "Có" if r["p"] < 0.05 else "Không"}
            for pair, r in data["mcnemar"].items()]), hide_index=True)
        st.caption("p-value chưa hiệu chỉnh cho 6 phép so sánh.")
    with t2:
        m = st.selectbox("Mô hình", names, index=names.index(best), key="class-model")
        a, c = st.columns(2, gap="large")
        a.markdown("**Confusion matrix (số ảnh)**")
        a.altair_chart(chart_confusion(models[m]["cm"]), width="stretch")
        pc = models[m]["per_class"]
        c.markdown("**Chỉ số theo bệnh**")
        c.dataframe(pd.DataFrame({"Bệnh": NAMES, "Precision": [pct(v) for v in pc["precision"]],
                                  "Recall": [pct(v) for v in pc["recall"]], "F1": [pct(v) for v in pc["f1"]]}), hide_index=True)
        st.markdown("**F1 của cả 4 mô hình**")
        show("f1.png")
    with t3:
        show("curves.png", "Trung bình 5 vòng trên tập validation")
    with t4:
        df = get_predictions()
        a, c = st.columns([2, 1], vertical_alignment="bottom")
        m = a.selectbox("Mô hình", names, index=names.index(best), key="error-model")
        view = df[df["model"] == m]
        if c.toggle("Chỉ hiện ảnh dự đoán sai", value=True):
            view = view[~view["ok"]]
        st.dataframe(view.sort_values("conf", ascending=False).assign(conf=lambda v: v["conf"] * 100)
                     [["image", "true", "pred", "conf"]], hide_index=True, column_config={
                         "image": "Ảnh", "true": "Nhãn thật", "pred": "Dự đoán",
                         "conf": st.column_config.ProgressColumn("Xác suất", format="%.0f%%", min_value=0, max_value=100)})
        show("errors.png", "Các ảnh ViT-S/16 dự đoán sai")
        show("gradcam.png", "Grad-CAM của ResNet-50")
    with t5:
        st.warning("Các mô hình học trên ảnh nền trắng và sai phần lớn trên ảnh chụp ngoài đồng.")
        st.dataframe(pd.DataFrame([{"Mô hình": m, "Accuracy trên ảnh UCI": pct(r["acc"]),
                                    "Accuracy trên ảnh ngoài đồng": pct(r["ext"]["acc"])}
                                   for m, r in models.items() if "ext" in r]), hide_index=True)
        st.caption("Gộp dự đoán của 5 mô hình trên 230 ảnh từ một bộ dữ liệu khác (89 ảnh bạc lá, 141 ảnh đốm nâu).")
        show("domain.png")


# ---------- trang dữ liệu ----------
def page_data():
    st.title("Dữ liệu và phương pháp")
    st.markdown(
        "- **Dữ liệu:** Rice Leaf Diseases, UCI Machine Learning Repository, "
        "[doi.org/10.24432/C5R013](https://doi.org/10.24432/C5R013).\n"
        "- **Tiền xử lý:** cắt khung bao quanh phiến lá, đưa về 224×224.\n"
        "- **Mô hình:** CNN huấn luyện từ đầu; ResNet-50, EfficientNet-B0 và ViT-S/16 fine-tune từ ImageNet.\n"
        "- **Đánh giá:** 5-fold phân tầng, mỗi vòng 72 ảnh train, 24 validation, 24 test.\n"
        "- **Trọng số trong app:** huấn luyện ở vòng 0; ảnh mẫu lấy từ phần test của vòng này.")
    st.subheader("Ảnh trong bộ dữ liệu")
    show("samples.png")
    st.subheader("Tiền xử lý và tăng cường dữ liệu")
    show("preprocess.png")


st.set_page_config(page_title="Phân loại bệnh lá lúa", page_icon="🌾", layout="wide")
st.html("<style>.block-container{max-width:1280px;padding-top:3rem}</style>")
st.navigation([st.Page(page_predict, title="Dự đoán", icon=":material/image_search:", default=True),
               st.Page(page_results, title="Kết quả", icon=":material/bar_chart:", url_path="ket-qua"),
               st.Page(page_data, title="Dữ liệu và phương pháp", icon=":material/dataset:", url_path="du-lieu")]).run()
