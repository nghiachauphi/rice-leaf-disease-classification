"""Giao diện web phân loại bệnh trên lá lúa.

streamlit run streamlit_app.py
"""
import hashlib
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

from analysis import (BLUR, BRIGHT, DARK, SMALL, WHITE_BORDER, entropy, flips, occlusion,  # noqa: E402
                      probs, quality, segment)
from components import lasso, paste_image  # noqa: E402
from data import CLASSES, SIZE, resize_rgb  # noqa: E402
from data import VI as NAMES  # noqa: E402
from gradcam import gradcam, load, overlay  # noqa: E402
from models import MODELS  # noqa: E402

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
    "Lá khỏe": dict(
        cause="Không có",
        signs="Phiến lá xanh đều, không có đốm, sọc hay vùng khô bất thường.",
        risk="–",
        care="Tiếp tục bón phân cân đối, giữ nước hợp lý và thăm đồng thường xuyên."),
    "Đạo ôn": dict(
        cause="Nấm *Pyricularia oryzae* (*Magnaporthe oryzae*)",
        signs="Vết bệnh hình thoi, tâm xám trắng, viền nâu; bệnh nặng các vết liền nhau làm cháy lá.",
        risk="Trời mát, ẩm, nhiều sương, bón thừa đạm, gieo sạ dày.",
        care="Dùng giống kháng, không bón thừa đạm, giữ nước ruộng, gieo sạ vừa phải, phát hiện sớm."),
    "Cháy bìa lá": dict(
        cause="Nấm *Microdochium oryzae* (*Monographella albescens*)",
        signs="Vết cháy lan từ chóp hoặc mép lá, có các vân đậm nhạt xen kẽ như gợn sóng.",
        risk="Thời tiết ẩm, bón nhiều đạm, lá bị xây xát, hạt giống nhiễm bệnh.",
        care="Dùng hạt giống sạch, bón đạm cân đối, dọn tàn dư lá bệnh."),
    "Khô vằn": dict(
        cause="Nấm *Rhizoctonia solani*",
        signs="Vết lớn loang lổ như vằn da hổ, tâm xám trắng, viền nâu; thường từ bẹ lá sát nước lan lên.",
        risk="Nóng ẩm, ruộng rậm rạp, bón thừa đạm, còn hạch nấm từ vụ trước.",
        care="Gieo sạ thưa hợp lý, bón đạm cân đối, vớt hạch nấm và tàn dư, vệ sinh cỏ dại."),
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
def prepare(raw):
    """Tiền xử lý giống src/predict.py, kèm chỉ số chất lượng. None nếu ảnh hỏng."""
    img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR) if raw else None
    if img is None:
        return None
    k = min(1, 720 / img.shape[1], 420 / img.shape[0])      # giới hạn cỡ ảnh xem trước
    view = cv2.resize(img, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if min(img.shape[:2]) * k >= 1 else img
    return dict(view=cv2.cvtColor(view, cv2.COLOR_BGR2RGB), x=resize_rgb(img), q=quality(img))


@st.cache_data(max_entries=64, show_spinner="Đang phân vùng lá...")
def find_lesions(raw, sensitivity, polygon):
    return segment(cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR), sensitivity, polygon)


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
def explain_cam(name, x, k):
    return overlay(x, gradcam(name, get_model(name), x, k)[0])


@st.cache_data(max_entries=16, show_spinner="Đang che từng vùng ảnh và đo lại (49 lần)...")
def explain_occlusion(name, x, k):
    heat, drop = occlusion(get_model(name), x, k)
    return overlay(x, heat), drop


# ---------- trang dự đoán ----------
def keep_upload():
    f = st.session_state.get("upload")
    st.session_state["raw"] = f.getvalue() if f else None


def choose_image():
    source = st.segmented_control("Nguồn ảnh", ["Tải lên hoặc dán", "Chụp ảnh", "Ảnh mẫu"], default="Tải lên hoặc dán")
    if source == "Ảnh mẫu":
        samples = sorted(SAMPLES.glob("*.jpg"), key=lambda p: CLASSES.index(p.stem))
        return st.selectbox("Ảnh mẫu", samples, format_func=lambda p: f"{VI[p.stem]} ({p.stem})").read_bytes()
    if source == "Chụp ảnh":
        f = st.camera_input("Chụp một lá lúa, để lá chiếm phần lớn khung hình")
        return f.getvalue() if f else None
    st.file_uploader("Ảnh lá lúa", type=["jpg", "jpeg", "png"], key="upload", on_change=keep_upload)
    pasted = paste_image("paste")
    if pasted:                                  # ảnh dán sau cùng thay cho ảnh đã tải lên
        st.session_state["raw"] = pasted
    return st.session_state.get("raw")


def quality_table(q):
    small = min(q["width"], q["height"]) < SMALL
    light = "Quá tối" if q["brightness"] < DARK else "Quá sáng" if q["brightness"] > BRIGHT else "Đạt"
    return pd.DataFrame([
        ("Kích thước", f"{q['width']} × {q['height']} px", f"cạnh ngắn ≥ {SMALL} px", "Nhỏ" if small else "Đạt"),
        ("Độ nét (phương sai Laplacian)", num(q["sharpness"], 0), f"≥ {BLUR}", "Mờ" if q["sharpness"] < BLUR else "Đạt"),
        ("Độ sáng trung bình (0–255)", num(q["brightness"], 0), f"{DARK}–{BRIGHT}", light),
        ("Viền ảnh màu trắng", pct(q["white_border"], 0), f"< {WHITE_BORDER * 100:.0f}%",
         "Đạt" if q["white_border"] < WHITE_BORDER else "Khác dữ liệu huấn luyện"),
    ], columns=["Chỉ số", "Giá trị", "Mức phù hợp", "Đánh giá"])


def tab_segment(raw, d):
    st.caption("Phân vùng theo màu: :blue[viền xanh dương] là phiến lá, :orange[vàng] là phần úa vàng, :red[đỏ] là phần hoại tử.")
    white = d["q"]["white_border"] >= WHITE_BORDER
    a, b = st.columns(2, gap="large")
    with a:
        st.markdown("**1. Khoanh quanh lá cần đo**")
        points = lasso(d["view"], f"lasso-{hashlib.md5(raw).hexdigest()}")
        level = st.slider("Độ nhạy", -10, 10, 0, help="Tăng nếu app bỏ sót vết bệnh, giảm nếu app tô nhầm phần lá xanh.")
    seg = find_lesions(raw, level, tuple(points) or None)
    with b:
        st.markdown("**2. Kết quả phân vùng**")
        if seg is None:
            st.info("Không tìm thấy vùng đổi màu lớn. Hãy khoanh quanh lá ở ảnh bên trái để đo.")
            return None
        st.image(seg["image"], width="stretch")
        if not seg["reliable"]:
            st.info("App mới tự tìm vùng đổi màu gần tâm ảnh. Hãy khoanh quanh lá ở ảnh bên trái để tính tỷ lệ tổn thương.")
            return None
        for col, (label, value) in zip(st.columns(3), [("Hoại tử", pct(seg["dead"])), ("Úa vàng", pct(seg["yellow"])),
                                                       ("Còn xanh", pct(max(0, 1 - seg["dead"] - seg["yellow"])))]):
            col.metric(label, value, border=True)
        st.caption(f"{seg['spots']} vết hoại tử. Tỷ lệ tính trên diện tích "
                   + ("vùng khoanh" if points and not white else "phiến lá")
                   + ". Đây là ước tính bằng ngưỡng màu, không phải do mô hình học sâu, và chưa được đối chiếu với đo thủ công.")
    return seg


def tab_image(d):
    a, b = st.columns([1, 2], gap="large")
    a.image(d["x"], caption=f"Ảnh đưa vào mô hình ({SIZE}×{SIZE})", width="stretch")
    b.dataframe(quality_table(d["q"]), hide_index=True)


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


def tab_explain(name, available, x, p):
    st.caption("Vùng đỏ là vùng ảnh hưởng nhiều nhất đến nhãn được chọn. Nếu vùng đỏ nằm ngoài vết bệnh, nên nghi ngờ kết quả.")
    order = [int(i) for i in p.argsort()[::-1]]
    k = st.selectbox("Giải thích cho nhãn", order, format_func=lambda i: f"{NAMES[i]} ({EN[NAMES[i]]}): {pct(float(p[i]))}",
                     help="Mặc định là nhãn được dự đoán. Chọn nhãn khác để xem mô hình dựa vào đâu khi nghĩ đến nhãn đó.")
    c1, c2, c3 = st.columns(3)
    c1.image(x, caption="Ảnh đưa vào mô hình", width="stretch")
    c2.image(explain_cam(name, x, k), caption=f"Grad-CAM của {name}", width="stretch")
    with c3:
        if st.toggle("Bản đồ che ảnh (occlusion)", key="occ", help="Che từng ô 32×32 và đo xác suất giảm bao nhiêu."):
            img, drop = explain_occlusion(name, x, k)
            st.image(img, caption=f"Che ô quan trọng nhất làm xác suất giảm {num(drop * 100)} điểm %", width="stretch")
    if st.toggle("So sánh Grad-CAM của các mô hình", key="cam-all", help="Lần đầu cần thêm vài giây để nạp mô hình."):
        for col, m in zip(st.columns(len(available)), available):
            q = float(classify(m, x)[0][k])
            col.image(explain_cam(m, x, k), caption=f"{m}: {NAMES[k]} {pct(q)}", width="stretch")
    if name == "EfficientNet-B0":
        st.caption("Khi thử trên 6 ảnh mẫu, che vùng đỏ của EfficientNet-B0 không làm xác suất giảm nhiều hơn che ngẫu nhiên, "
                   "nên bản đồ của mô hình này kém tin cậy hơn ba mô hình còn lại.")
    if name == "ViT-S/16":
        st.caption("Grad-CAM vốn thiết kế cho mạng tích chập. Với ViT, bản đồ tính trên lưới 14×14 mảnh ảnh nên chỉ mang tính gần đúng.")


def tab_disease(top):
    for col, n in zip([c for _ in range(2) for c in st.columns(3)], NAMES):
        with col.container(border=True, height="stretch"):
            st.markdown(f"**{n}** ({EN[n]})" + (" :green-badge[Dự đoán]" if n == top else ""))
            i = INFO[n]
            st.markdown(f"**Tác nhân:** {i['cause']}\n\n**Dấu hiệu:** {i['signs']}\n\n"
                        f"**Điều kiện thuận lợi:** {i['risk']}\n\n**Phòng trừ chung:** {i['care']}")
    st.caption("Thông tin tham khảo chung. Hãy hỏi cán bộ kỹ thuật địa phương trước khi dùng thuốc.")


def report(name, d, seg, p, tta, ms, top):
    q, s = d["q"], np.sort(p)[::-1]
    rows = [("Mô hình", name), ("Dự đoán", top), ("Tên tiếng Anh", EN[top])]
    rows += [(f"Xác suất {n} - {EN[n]} (%)", num(float(v) * 100, 2)) for n, v in zip(NAMES, p)]
    rows += [("Chênh lệch hạng 1 và 2 (điểm %)", num(float(s[0] - s[1]) * 100, 2)),
             ("Entropy chuẩn hóa", num(entropy(p), 3)),
             ("Số bản lật cùng dự đoán", f"{int((tta.argmax(1) == p.argmax()).sum())} trên {len(tta)}"),
             ("Thời gian suy luận (ms)", num(ms)), ("Rộng (px)", q["width"]), ("Cao (px)", q["height"]),
             ("Độ nét", num(q["sharpness"])), ("Độ sáng", num(q["brightness"])),
             ("Viền trắng (%)", num(q["white_border"] * 100))]
    if seg:
        rows += [("Hoại tử ước tính (%)", num(seg["dead"] * 100, 2)), ("Úa vàng ước tính (%)", num(seg["yellow"] * 100, 2)),
                 ("Số vết hoại tử ước tính", seg["spots"])]
    return pd.DataFrame(rows, columns=["Thông số", "Giá trị"]).to_csv(index=False, sep=";").encode("utf-8-sig")


def page_predict():
    st.title("Phân loại bệnh trên lá lúa")
    st.caption("Nhận dạng 5 bệnh (bạc lá, đốm nâu, đạo ôn, cháy bìa lá, khô vằn) và lá khỏe từ ảnh lá lúa.")
    available = [m for m in MODELS if (WEIGHTS / f"{slug(m)}.pt").exists()]
    if not available:
        st.error("Chưa có trọng số trong thư mục weights/. Hãy chạy src/export_weights.py (xem README).")
        return
    metrics = get_metrics()["models"]
    best = max(available, key=lambda m: metrics[m]["acc"])
    with st.sidebar:
        name = st.selectbox("Mô hình", available, index=available.index(best),
                            format_func=lambda m: f"{m} (5-fold: {pct(metrics[m]['acc'])})")
        r = metrics[name]
        st.caption(f"{num(r['params'] / 1e6, 2)} triệu tham số · Macro F1 {pct(r['f1'])} · AUC {num(r['auc'], 3)}")

    left, right = st.columns([5, 6], gap="large")
    with left:
        raw = choose_image()
    if raw is None:
        right.info("Tải lên, dán (Ctrl+V) hoặc chụp một ảnh để bắt đầu. Kết quả tốt nhất khi một lá chiếm phần lớn khung hình, đủ nét và đủ sáng. Chưa có ảnh? Chọn **Ảnh mẫu**.")
        return
    d = prepare(raw)
    if d is None:
        st.error("Không đọc được ảnh. Hãy thử file JPG hoặc PNG khác.")
        return
    left.image(d["view"], caption="Ảnh gốc")

    p, tta, ms = classify(name, d["x"])
    k = int(p.argmax())
    top, order, conf = NAMES[k], p.argsort()[::-1], float(p.max())
    unusual = d["q"]["white_border"] >= WHITE_BORDER
    same = int((tta.argmax(1) == k).sum())
    with right.container(border=True):
        st.markdown("Kết quả dự đoán")
        badge = (":orange-badge[:material/warning: Ảnh khác dữ liệu huấn luyện]" if unusual else
                 ":orange-badge[:material/help: Chưa chắc chắn]" if conf < 0.6 or same < len(tta)
                 or metrics[name]["per_class"]["precision"][k] < 0.6 else
                 ":green-badge[:material/check: Dự đoán ổn định]")
        st.markdown(f"## {top}\n#### {EN[top]}\n{badge}")
        for i in order:
            st.progress(float(np.clip(p[i], 0, 1)), text=f"{NAMES[i]} ({CLASSES[i]}): **{pct(float(p[i]))}**")
        if unusual:
            st.warning("Ảnh có nền trắng, trong khi mô hình chỉ học từ ảnh chụp ngoài ruộng. Kết quả có thể không đáng tin cậy.")
        else:
            prec = metrics[name]["per_class"]["precision"][k]
            if prec < 0.6:
                st.warning(f"Nên thận trọng: khi {name} đoán **{top}**, kết quả chỉ đúng {pct(prec, 0)} số lần "
                           "trong cross-validation.")
            label, ok, n = reliability(name, conf)
            st.caption(f"Trong 5-fold cross-validation, {name} đúng {ok}/{n} ảnh có xác suất {label}.")

    cols = st.columns(4)
    cols[0].metric("Xác suất cao nhất", pct(conf), border=True)
    cols[1].metric("Chênh lệch hạng 1 và 2", f"{num(float(p[order[0]] - p[order[1]]) * 100)} điểm", border=True,
                   help="Càng nhỏ thì mô hình càng phân vân giữa hai nhãn.")
    cols[2].metric("Độ bất định (entropy)", num(entropy(p), 2), border=True,
                   help="0: chắc chắn hoàn toàn. 1: mọi nhãn có xác suất ngang nhau.")
    cols[3].metric("Ổn định khi lật ảnh", f"{same}/{len(tta)}", border=True,
                   help="Số bản (ảnh gốc, lật ngang, lật dọc, lật cả hai) cho cùng dự đoán.")

    t0, t3, t2, t1, t4 = st.tabs(["Phân vùng tổn thương", "Grad-CAM", "So sánh mô hình", "Chất lượng ảnh", "Thông tin bệnh"])
    with t0:
        seg = tab_segment(raw, d)
    with t1:
        tab_image(d)
    with t2:
        tab_compare(available, d["x"], metrics)
    with t3:
        tab_explain(name, available, d["x"], p)
    with t4:
        tab_disease(top)

    st.download_button("Tải báo cáo phân tích (CSV)", report(name, d, seg, p, tta, ms, top),
                       "phan_tich_la_lua.csv", "text/csv", icon=":material/download:", on_click="ignore")
    st.caption(f"Thời gian suy luận: {num(ms, 0)} ms. Mô hình chỉ biết 6 nhãn, nên ảnh bệnh khác hoặc ảnh không phải "
               "lá lúa vẫn được gán vào một trong sáu nhãn. Kết quả chỉ để tham khảo, không thay cho chẩn đoán của cán bộ kỹ thuật.")


# ---------- trang kết quả ----------
def chart_accuracy(models):
    df = pd.DataFrame([dict(model=m, acc=r["acc"], lo=r["ci"][0], hi=r["ci"][1], text=pct(r["acc"]))
                       for m, r in models.items()])
    tip = [alt.Tooltip("model", title="Mô hình"), alt.Tooltip("acc", title="Accuracy", format=".1%"),
           alt.Tooltip("lo", title="Cận dưới 95%", format=".1%"), alt.Tooltip("hi", title="Cận trên 95%", format=".1%")]
    title = "Accuracy và khoảng tin cậy 95%"
    y = alt.Y("model:N", sort=sorted(models, key=lambda m: -models[m]["acc"]), title=None)
    scale = alt.Scale(domain=[0.4, 1])
    x = alt.X("acc:Q", title=title, scale=scale, axis=alt.Axis(format="%"))
    base = alt.Chart(df)
    return (base.mark_rule(strokeWidth=2, color=GREEN, opacity=0.5).encode(y=y, x=alt.X("lo:Q", title=title, scale=scale), x2="hi:Q", tooltip=tip)
            + base.mark_circle(size=130, color=GREEN, opacity=1).encode(y=y, x=x, tooltip=tip)
            + base.mark_text(dy=-14, fontSize=13, color="#6b7280").encode(y=y, x=x, text="text")).properties(height=230)


def chart_confusion(cm):
    df = pd.DataFrame([dict(true=NAMES[i], pred=NAMES[j], n=cm[i][j], share=cm[i][j] / sum(cm[i])) for i in range(len(NAMES)) for j in range(len(NAMES))])
    base = alt.Chart(df).encode(
        x=alt.X("pred:N", sort=NAMES, title="Dự đoán", axis=alt.Axis(labelAngle=0)),
        y=alt.Y("true:N", sort=NAMES, title="Thực tế"),
        tooltip=[alt.Tooltip("true", title="Thực tế"), alt.Tooltip("pred", title="Dự đoán"), alt.Tooltip("n", title="Số ảnh"),
                 alt.Tooltip("share", title="Tỷ lệ của nhãn thật", format=".1%")])
    return (base.mark_rect(cornerRadius=4, stroke="white", strokeWidth=2).encode(
                color=alt.Color("share:Q", scale=alt.Scale(range=["#edf5ee", "#1b5e20"], domain=[0, 1]), legend=None))
            + base.mark_text(fontSize=15).encode(
                text="n:Q", color=alt.condition("datum.share > 0.5", alt.value("white"), alt.value("#1f2a1f")))).properties(height=380)


def show(file, caption=None):
    if (RESULTS / file).exists():
        st.image(str(RESULTS / file), caption=caption, width="stretch")


def page_results():
    st.title("Kết quả thực nghiệm")
    data = get_metrics()
    st.caption(f"5-fold cross-validation trên {data['n']} ảnh gốc của Rice Disease Dataset (Kaggle), 6 nhãn. "
               f"Ảnh cùng một lá hoặc chụp liên tiếp được gom nhóm ({data['groups']} nhóm), không nhóm nào nằm ở hai tập khác nhau.")
    models = data["models"]
    names = list(models)
    best = max(names, key=lambda m: models[m]["acc"])
    b = models[best]
    for col, (label, value) in zip(st.columns(4), [("Mô hình tốt nhất", best), ("Accuracy", pct(b["acc"])),
                                                   ("Macro F1", pct(b["f1"])), ("AUC", num(b["auc"], 3))]):
        col.metric(label, value, border=True)

    t1, t2, t3, t4, t5 = st.tabs(["So sánh mô hình", "Theo từng bệnh", "Huấn luyện", "Phân tích lỗi", "Cách chia dữ liệu"])
    with t1:
        st.altair_chart(chart_accuracy(models), width="stretch")
        st.dataframe(pd.DataFrame([{
            "Mô hình": m, "Accuracy": pct(r["acc"]), "Khoảng tin cậy 95%": f"{pct(r['ci'][0])} – {pct(r['ci'][1])}",
            "Độ lệch chuẩn giữa các vòng": pct(r["fold_std"]), "Precision": pct(r["precision"]), "Recall": pct(r["recall"]),
            "Macro F1": pct(r["f1"]), "AUC": num(r["auc"], 3), "Tham số (triệu)": num(r["params"] / 1e6, 2),
            "Huấn luyện (giây/vòng)": num(r["train_s"], 0)}
            for m, r in models.items()]), hide_index=True)
        st.markdown("**Kiểm định McNemar giữa từng cặp mô hình**")
        st.dataframe(pd.DataFrame([{
            "Cặp mô hình": pair, "Chỉ mô hình đầu đúng": r["only_first"], "Chỉ mô hình sau đúng": r["only_second"],
            "p-value": num(r["p"], 4), "Khác biệt ở mức 5%": "Có" if r["p"] < 0.05 else "Không"}
            for pair, r in data["mcnemar"].items()]), hide_index=True)
        st.caption("p-value chưa hiệu chỉnh cho 6 phép so sánh và giả định các ảnh độc lập. "
                   "Khoảng tin cậy của accuracy tính bằng bootstrap theo nhóm ảnh.")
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
        show("errors.png", f"Ảnh {best} dự đoán sai với xác suất cao nhất, mỗi nhóm một ảnh")
        show("gradcam.png", "Grad-CAM của ResNet-50: bốn ảnh đúng (trái), bốn ảnh sai (phải)")
    with t5:
        st.markdown("Nhiều ảnh trong bộ dữ liệu chụp cùng một lá, cách nhau vài giây. Nếu chia ngẫu nhiên, ảnh của cùng một lá "
                    "nằm ở cả train lẫn test và làm accuracy cao hơn thực tế.")
        show("groups.png", "Ảnh trong cùng một nhóm")
        rs = data.get("random_split")
        if rs:
            st.dataframe(pd.DataFrame([{"Mô hình": m, "Accuracy khi chia theo nhóm": pct(models[m]["acc"]),
                                        "Accuracy khi chia ngẫu nhiên": pct(r["acc"]),
                                        "Chênh lệch (điểm %)": num((r["acc"] - models[m]["acc"]) * 100)}
                                       for m, r in rs.items()]), hide_index=True)
            st.caption("Các con số khác trong app đều dùng cách chia theo nhóm.")


# ---------- trang dữ liệu ----------
def page_data():
    st.title("Dữ liệu và phương pháp")
    st.markdown(
        "- **Dữ liệu:** Rice Disease Dataset, Kaggle "
        "([anshulm257/rice-disease-dataset](https://www.kaggle.com/datasets/anshulm257/rice-disease-dataset)), 3.829 ảnh, 6 nhãn.\n"
        "- **Làm sạch:** bỏ 2.931 ảnh đã tăng cường sẵn (`aug_*`) và 31 ảnh trùng, còn 867 ảnh gốc.\n"
        "- **Tiền xử lý:** đưa ảnh về 224×224 và chuẩn hóa theo ImageNet.\n"
        "- **Mô hình:** CNN huấn luyện từ đầu; ResNet-50, EfficientNet-B0 và ViT-S/16 fine-tune từ ImageNet.\n"
        "- **Đánh giá:** 5-fold phân tầng theo nhóm ảnh; mỗi vòng 3 phần train, 1 phần validation, 1 phần test.\n"
        "- **Trọng số trong app:** huấn luyện ở vòng 1; ảnh mẫu lấy từ phần test của vòng này.")
    counts = get_metrics()["counts"]
    st.dataframe(pd.DataFrame({"Nhãn": NAMES, "Tên tiếng Anh": CLASSES, "Số ảnh gốc": counts}), hide_index=True)
    st.subheader("Ảnh trong bộ dữ liệu")
    show("samples.png")
    st.subheader("Tiền xử lý và tăng cường dữ liệu")
    show("preprocess.png")


st.set_page_config(page_title="Phân loại bệnh lá lúa", page_icon="🌾", layout="wide")
st.html("<style>.block-container{max-width:1280px;padding-top:3rem}</style>")
st.navigation([st.Page(page_predict, title="Dự đoán", icon=":material/image_search:", default=True),
               st.Page(page_results, title="Kết quả", icon=":material/bar_chart:", url_path="ket-qua"),
               st.Page(page_data, title="Dữ liệu và phương pháp", icon=":material/dataset:", url_path="du-lieu")]).run()
