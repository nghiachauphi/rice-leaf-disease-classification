"""Giao diện web phân loại bệnh trên lá lúa.

streamlit run streamlit_app.py
"""
import hashlib
import itertools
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

import chat  # noqa: E402
import faq  # noqa: E402
from analysis import (BLUR, BRIGHT, DARK, SMALL, WHITE_BORDER, crop_leaf, entropy, flips, occlusion,  # noqa: E402
                      probs, quality, segment)
from components import lasso, paste_image  # noqa: E402
from data import CLASSES, SIZE, SOURCE_VI, resize_rgb  # noqa: E402
from data import VI as NAMES  # noqa: E402
from gradcam import gradcam, load, overlay  # noqa: E402
from models import ENSEMBLE, MODELS, PARTS, Ensemble  # noqa: E402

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


def num_vn(n):
    return f"{n:,}".replace(",", ".")


# ---------- nạp dữ liệu và tính toán ----------
@st.cache_resource(max_entries=len(MODELS) + 1, show_spinner="Đang nạp mô hình...")
def get_model(name):
    if name == ENSEMBLE:
        return Ensemble([get_model(m) for m in PARTS]).eval()
    return load(name, WEIGHTS / f"{slug(name)}.pt")


@st.cache_data
def get_metrics():
    return json.loads((RESULTS / "metrics.json").read_text(encoding="utf-8"))


@st.cache_data
def get_predictions():
    """Bảng dài: ảnh, nguồn, mô hình, nhãn thật, dự đoán, độ tin cậy, đúng/sai (từ 5-fold cross-validation)."""
    df = pd.read_csv(RESULTS / "predictions.csv", encoding="utf-8-sig")
    df = df.melt(["image", "source", "true"], var_name="model", value_name="raw")
    part = df.pop("raw").str.extract(r"^(.*) \(([\d.]+)\)$")
    df["pred"], df["conf"] = part[0].map(VI), part[1].astype(float)
    df["true"], df["source"] = df["true"].map(VI), df["source"].map(SOURCE_VI)
    df["image"] = df["image"].str.rsplit("/", n=2).str[1:].str.join("/")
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


@st.cache_data(max_entries=32, show_spinner=False)
def crop_input(raw, polygon):
    return resize_rgb(crop_leaf(cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR), polygon))


def lasso_key(raw):
    return f"lasso-{hashlib.md5(raw).hexdigest()}"


def lasso_points(raw):
    """Vùng đã khoanh, đọc từ trạng thái vì phần dự đoán được vẽ trước tab khoanh lá."""
    pts = (st.session_state.get(lasso_key(raw)) or {}).get("points") or []
    return tuple((float(p[0]), float(p[1])) for p in pts if len(p) == 2)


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
    """Trả về (byte ảnh, có cần hiện ảnh xem trước không)."""
    source = st.segmented_control("Nguồn ảnh", ["Tải lên / dán", "Chụp ảnh", "Ảnh mẫu"], default="Tải lên / dán",
                                  label_visibility="collapsed", width="stretch")
    if source == "Ảnh mẫu":
        samples = sorted(SAMPLES.glob("*.jpg"), key=lambda p: CLASSES.index(p.stem))
        return st.selectbox("Ảnh mẫu", samples, format_func=lambda p: f"{VI[p.stem]} ({p.stem})",
                            label_visibility="collapsed").read_bytes(), True
    if source == "Chụp ảnh":
        f = st.camera_input("Chụp một lá lúa", label_visibility="collapsed")
        return (f.getvalue() if f else None), False
    st.file_uploader("Ảnh lá lúa", type=["jpg", "jpeg", "png"], key="upload", on_change=keep_upload, label_visibility="collapsed")
    pasted = paste_image("paste")
    if pasted:                                  # ảnh dán sau cùng thay cho ảnh đã tải lên
        st.session_state["raw"] = pasted
    return st.session_state.get("raw"), True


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
    a, b = st.columns(2)
    with a:
        st.markdown("**1. Khoanh quanh một lá**")
        points = lasso(d["view"], lasso_key(raw))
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
        st.caption(f"{seg['spots']} vết hoại tử, tính trên " + ("vùng khoanh" if points and not white else "phiến lá")
                   + ". Ước tính bằng ngưỡng màu, chưa đối chiếu với đo thủ công.")
    return seg


def tab_image(d, x):
    st.dataframe(quality_table(d["q"]), hide_index=True)
    st.image(x, caption=f"Ảnh đưa vào mô hình ({SIZE}×{SIZE})")


def tab_compare(available, x, metrics):
    st.caption("Chạy cùng một ảnh qua các mô hình. Kết quả đáng tin hơn khi các mô hình đồng ý với nhau.")
    if not st.toggle("Chạy tất cả mô hình", value=False, help="Lần đầu cần thêm vài giây để nạp mô hình."):
        return
    rows, votes, table = [], [], {"Nhãn": NAMES}
    for m in available:
        p, _, ms = classify(m, x)
        votes.append(NAMES[int(p.argmax())])
        table[m] = p.astype(float) * 100
        rows.append({"Mô hình": m, "Dự đoán": f"{votes[-1]} ({EN[votes[-1]]})", "Thời gian (ms)": round(ms),
                     "Accuracy 5-fold": metrics[m]["acc"] * 100})
    top = max(NAMES, key=votes.count)
    st.markdown(f"**Đồng thuận: {votes.count(top)}/{len(votes)} mô hình** chọn {top} ({EN[top]})")
    st.dataframe(pd.DataFrame(rows), hide_index=True,
                 column_config={"Accuracy 5-fold": st.column_config.NumberColumn(format="%.1f%%")})
    st.dataframe(pd.DataFrame(table), hide_index=True, column_config={
        m: st.column_config.ProgressColumn(m, format="%.1f%%", min_value=0, max_value=100, width=110) for m in available}, row_height=30)


def tab_explain(name, available, x, p):
    st.caption("Vùng đỏ là vùng ảnh hưởng nhiều nhất đến nhãn được chọn. Nếu vùng đỏ nằm ngoài vết bệnh, nên nghi ngờ kết quả.")
    order = [int(i) for i in p.argsort()[::-1]]
    k = st.selectbox("Giải thích cho nhãn", order, format_func=lambda i: f"{NAMES[i]} ({EN[NAMES[i]]}): {pct(float(p[i]))}",
                     help="Mặc định là nhãn được dự đoán. Chọn nhãn khác để xem mô hình dựa vào đâu khi nghĩ đến nhãn đó.")
    view = st.segmented_control("Cách xem", ["Mô hình đang chọn", "So sánh các mô hình", "Che ảnh (occlusion)"],
                                default="Mô hình đang chọn", key="cam-view", label_visibility="collapsed")
    if view == "So sánh các mô hình":
        for col, m in zip(st.columns(len(available)), available):
            q = float(classify(m, x)[0][k])
            col.image(explain_cam(m, x, k), caption=f"{m}: {pct(q)}", width="stretch")
        st.caption(f"Phần trăm là xác suất mỗi mô hình gán cho nhãn {NAMES[k]}.")
        return
    c1, c2 = st.columns(2)
    if name == ENSEMBLE and view != "Che ảnh (occlusion)":
        for col, m in zip((c1, c2), PARTS):
            col.image(explain_cam(m, x, k), caption=f"Grad-CAM của {m}: {pct(float(classify(m, x)[0][k]))}", width="stretch")
        st.caption("Bản đồ của ViT tính trên lưới 14×14 mảnh ảnh nên chỉ mang tính gần đúng.")
        return
    c1.image(x, caption="Ảnh đưa vào mô hình", width="stretch")
    if view == "Che ảnh (occlusion)":
        img, drop = explain_occlusion(name, x, k)
        c2.image(img, caption=f"Che ô quan trọng nhất làm xác suất giảm {num(drop * 100)} điểm %", width="stretch")
        return
    c2.image(explain_cam(name, x, k), caption=f"Grad-CAM của {name}", width="stretch")
    if name == "ViT-S/16":
        st.caption("Grad-CAM vốn thiết kế cho mạng tích chập. Với ViT, bản đồ tính trên lưới 14×14 mảnh ảnh nên chỉ mang tính gần đúng.")


def tab_disease(top):
    n = st.selectbox("Nhãn", NAMES, index=NAMES.index(top), format_func=lambda n: f"{n} ({EN[n]})" + (" – dự đoán" if n == top else ""))
    i = INFO[n]
    st.markdown(f"**Tác nhân:** {i['cause']}\n\n**Dấu hiệu:** {i['signs']}\n\n"
                f"**Điều kiện thuận lợi:** {i['risk']}\n\n**Phòng trừ chung:** {i['care']}")
    st.caption("Thông tin tham khảo chung. Hãy hỏi cán bộ kỹ thuật địa phương trước khi dùng thuốc.")


def report(name, d, seg, p, tta, ms, top, split, roi):
    q, s = d["q"], np.sort(p)[::-1]
    rows = [("Mô hình", name), ("Kết luận", "Chưa kết luận được (hai mô hình bất đồng)" if split else top),
            ("Nhãn có xác suất cao nhất", top), ("Tên tiếng Anh", EN[top]),
            ("Vùng dự đoán", "Vùng đã khoanh" if roi else "Cả ảnh")]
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


def summary(name, p, same, n_flips, split, each, unusual, roi, seg):
    """Mô tả kết quả bằng lời để trang Hỏi đáp dùng làm ngữ cảnh."""
    order = p.argsort()[::-1]
    lines = [f"Mô hình: {name}, dự đoán trên " + ("vùng lá người dùng đã khoanh." if roi else "cả ảnh."),
             "Xác suất: " + "; ".join(f"{NAMES[i]} {pct(float(p[i]))}" for i in order) + "."]
    if split:
        lines.append("Kết luận: CHƯA KẾT LUẬN ĐƯỢC vì hai mô hình bất đồng ("
                     + "; ".join(f"{m} chọn {NAMES[int(q.argmax())]}" for m, q in each.items()) + "). Nên chụp gần một lá rồi thử lại.")
    else:
        lines.append(f"Kết luận: {NAMES[order[0]]}.")
    lines.append(f"Ổn định khi lật ảnh: {same}/{n_flips} bản cho cùng dự đoán.")
    if unusual:
        lines.append("Cảnh báo: ảnh có nền trắng, khác ảnh huấn luyện nên kết quả kém tin cậy.")
    if seg:
        lines.append(f"Tổn thương ước tính theo màu: hoại tử {pct(seg['dead'])}, úa vàng {pct(seg['yellow'])}, {seg['spots']} vết.")
    return "\n".join(f"- {t}" for t in lines)


def page_predict():
    available = [m for m in MODELS if (WEIGHTS / f"{slug(m)}.pt").exists()]
    if not available:
        st.error("Chưa có trọng số trong thư mục weights/. Hãy chạy src/export_weights.py (xem README).")
        return
    data = get_metrics()
    metrics = {**data["models"], ENSEMBLE: data["ensemble"]}
    options = ([ENSEMBLE] if set(PARTS) <= set(available) else []) + available
    left, mid, right = st.columns([3, 3.4, 6.6])
    with left:
        st.title("Phân loại bệnh trên lá lúa")
        name = st.selectbox("Mô hình", options, label_visibility="collapsed",
                            format_func=lambda m: f"{m} (5-fold: {pct(metrics[m]['acc'])})")
        raw, preview = choose_image()
    st.session_state.pop("last-result", None)       # trang Hỏi đáp chỉ nói về ảnh đang mở
    if raw is None:
        with mid.container(border=True):
            st.markdown("**Bắt đầu**\n\nTải lên, dán (Ctrl+V) hoặc chụp một ảnh. Chưa có ảnh? Chọn **Ảnh mẫu**.\n\n"
                        "Kết quả tốt nhất khi một lá chiếm phần lớn khung hình, đủ nét và đủ sáng.")
        with right.container(border=True):
            st.markdown("**Nhận dạng 6 nhãn**\n\n" + "\n".join(f"- {n} ({EN[n]})" for n in NAMES))
            st.caption("Kết quả chỉ để tham khảo, không thay cho chẩn đoán của cán bộ kỹ thuật.")
        return
    d = prepare(raw)
    if d is None:
        mid.error("Không đọc được ảnh. Hãy thử file JPG hoặc PNG khác.")
        return
    if preview:
        left.container(key="preview").image(d["view"], width="stretch")
    points = lasso_points(raw)
    roi = bool(points) and left.toggle("Chỉ dự đoán vùng đã khoanh", value=False, key="use-roi",
                                       help="Chỉ bật khi ảnh có nhiều lá mang bệnh khác nhau. Khi thử trên 430 ảnh kiểm tra, "
                                            "tự động cắt sát lá làm accuracy giảm từ 90,2% xuống 80,0%.")
    x = crop_input(raw, points) if roi else d["x"]

    p, tta, ms = classify(name, x)
    each = {m: classify(m, x)[0] for m in PARTS} if name == ENSEMBLE else {}
    split = len({int(q.argmax()) for q in each.values()}) > 1
    k = int(p.argmax())
    top, order, conf = NAMES[k], p.argsort()[::-1], float(p.max())
    unusual = d["q"]["white_border"] >= WHITE_BORDER
    same = int((tta.argmax(1) == k).sum())
    prec = metrics[name]["per_class"]["precision"][k]
    with mid.container(border=True):
        badge = (":orange-badge[:material/warning: Ảnh khác dữ liệu huấn luyện]" if unusual else
                 ":orange-badge[:material/help: Chưa chắc chắn]" if conf < 0.6 or same < len(tta) or prec < 0.6 else
                 ":green-badge[:material/check: Dự đoán ổn định]")
        if split:
            st.markdown("### Chưa kết luận được\n:orange-badge[:material/call_split: Hai mô hình bất đồng]")
        else:
            st.markdown(f"### {top}\n**{EN[top]}** {badge}")
        for i in order:
            st.progress(float(np.clip(p[i], 0, 1)), text=f"{NAMES[i]} ({CLASSES[i]}): **{pct(float(p[i]))}**")
        label, ok, n = reliability(name, conf)
        tip = f"Trong 5-fold cross-validation, {name} đúng {ok}/{n} ảnh có xác suất {label}."
        if split:
            r = data["ensemble"]["disagree"]
            st.markdown(":small[:orange[:material/warning: " + "; ".join(
                f"{m} chọn **{NAMES[int(q.argmax())]}** ({pct(float(q.max()), 0)})" for m, q in each.items())
                + ". Hãy chụp gần một lá rồi thử lại.]]",
                help=f"Trong 5-fold cross-validation, khi hai mô hình bất đồng, kết quả gộp chỉ đúng {r['correct']}/{r['n']} ảnh.")
        elif unusual:
            white = data["external"][name]["app"].values()
            hit_white, len_white = (sum(v[i] for v in white) for i in (0, 1))
            st.markdown(f":small[:orange[:material/warning: Ảnh có nền trắng, khác ảnh huấn luyện. Trên {len_white} ảnh nền trắng "
                        f"của bộ UCI, mô hình chỉ đúng {hit_white} ảnh.]]")
        elif prec < 0.6:
            st.markdown(f":small[:orange[:material/warning: Nên thận trọng: khi {name} đoán {top}, kết quả chỉ đúng "
                        f"{pct(prec, 0)} số lần trong cross-validation.]]", help=tip)
        else:
            st.markdown(f":small[{tip}]")
        a, b = st.columns(2)
        a.metric("Chênh hạng 1–2", f"{num(float(p[order[0]] - p[order[1]]) * 100)} điểm",
                 help="Chênh lệch xác suất giữa hai nhãn cao nhất. Càng nhỏ thì mô hình càng phân vân.")
        b.metric("Entropy", num(entropy(p), 2), help="Độ bất định. 0: chắc chắn hoàn toàn. 1: mọi nhãn có xác suất ngang nhau.")
        a.metric("Ổn định khi lật", f"{same}/{len(tta)}",
                 help="Số bản (ảnh gốc, lật ngang, lật dọc, lật cả hai) cho cùng dự đoán.")
        b.metric("Thời gian", f"{num(ms, 0)} ms", help="Thời gian suy luận cho một ảnh.")

    with right:
        t0, t3, t2, t1, t4 = st.tabs(["Phân vùng tổn thương", "Grad-CAM", "So sánh mô hình", "Chất lượng ảnh", "Thông tin bệnh"])
        with t0:
            seg = tab_segment(raw, d)
        with t1:
            tab_image(d, x)
        with t2:
            tab_compare(available, x, metrics)
        with t3:
            tab_explain(name, available, x, p)
        with t4:
            tab_disease(top)
    st.session_state["last-result"] = summary(name, p, same, len(tta), split, each, unusual, roi, seg)
    mid.download_button("Tải báo cáo (CSV)", report(name, d, seg, p, tta, ms, top, split, roi), "phan_tich_la_lua.csv", "text/csv",
                        icon=":material/download:", on_click="ignore", width="stretch")
    far = data["new_source"]
    left.caption(f"Mô hình chỉ biết 6 nhãn. Với ảnh từ nguồn chưa từng học, thử nghiệm chỉ đúng {pct(far['acc'], 0)}. "
                 "Kết quả chỉ để tham khảo, không thay cho chẩn đoán của cán bộ kỹ thuật.")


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
            + base.mark_text(dy=-14, fontSize=13, color="#6b7280").encode(y=y, x=x, text="text")).properties(height=200)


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
                text="n:Q", color=alt.condition("datum.share > 0.5", alt.value("white"), alt.value("#1f2a1f")))).properties(height=270)


def show(file, caption=None):
    if (RESULTS / file).exists():
        st.image(str(RESULTS / file), caption=caption, width="stretch")


def tab_sources(data):
    a, c = st.columns(2, gap="large")
    a.markdown(f"**Nguồn đã học** ({ENSEMBLE}, 5-fold)")
    a.dataframe(pd.DataFrame([{"Nguồn": SOURCE_VI[s], "Số ảnh": r["n"], "Accuracy": pct(r["acc"][ENSEMBLE]),
                               "Bạc lá đúng": "{}/{}".format(*r["recall"][CLASSES[0]])}
                              for s, r in data["sources"].items()]), hide_index=True)
    a.caption("Bạc lá của bộ Kaggle hay bị đoán sai vì ảnh khác hẳn bạc lá của ba nguồn còn lại. "
              "Cần người có chuyên môn xem lại nhãn.")
    far, old = data["new_source"], data["kaggle_only"]["new_source"]
    ratio = lambda r, k: "{}/{}".format(*r["recall"][k])
    c.markdown(f"**Nguồn chưa từng học:** {far['n']} ảnh {SOURCE_VI[far['source']]}, không dùng khi huấn luyện")
    c.dataframe(pd.DataFrame(
        [{"Nhãn": "Tất cả", "Chỉ học Kaggle": pct(old["acc"]), "Học thêm 2 nguồn": pct(far["acc"])}]
        + [{"Nhãn": VI[k], "Chỉ học Kaggle": ratio(old, k), "Học thêm 2 nguồn": ratio(far, k)} for k in far["recall"]]), hide_index=True)
    c.caption("Đây là con số gần nhất với ảnh bạn tự chụp hoặc lấy trên mạng.")


def page_results():
    st.title("Kết quả thực nghiệm")
    data = get_metrics()
    st.caption(f"5-fold cross-validation trên {num_vn(data['n'])} ảnh gốc từ 4 nguồn, 6 nhãn. "
               f"Ảnh cùng một lá hoặc chụp liên tiếp được gom nhóm ({num_vn(data['groups'])} nhóm), không nhóm nào nằm ở hai tập khác nhau.")
    models = data["models"]
    names = list(models)
    best = max(names, key=lambda m: models[m]["acc"])
    b = models[best]
    for col, (label, value) in zip(st.columns(4), [("Mô hình tốt nhất", best), ("Accuracy", pct(b["acc"])),
                                                   ("Macro F1", pct(b["f1"])), ("AUC", num(b["auc"], 3))]):
        col.metric(label, value)

    t1, t6, t2, t8, t3, t4, t7, t5 = st.tabs(["So sánh mô hình", "Kiểm định", "Theo từng bệnh", "Theo nguồn ảnh", "Huấn luyện", "Phân tích lỗi",
                                            "Ảnh sai và Grad-CAM", "Cách chia dữ liệu"])
    with t1:
        st.altair_chart(chart_accuracy(models), width="stretch")
        st.dataframe(pd.DataFrame([{
            "Mô hình": m, "Accuracy": pct(r["acc"]), "Khoảng tin cậy 95%": f"{pct(r['ci'][0])} – {pct(r['ci'][1])}",
            "Độ lệch chuẩn giữa các vòng": pct(r["fold_std"]), "Precision": pct(r["precision"]), "Recall": pct(r["recall"]),
            "Macro F1": pct(r["f1"]), "AUC": num(r["auc"], 3), "Tham số (triệu)": num(r["params"] / 1e6, 2),
            "Huấn luyện (giây/vòng)": num(r["train_s"], 0)}
            for m, r in models.items()]), hide_index=True)
    with t6:
        st.markdown("**Kiểm định McNemar giữa từng cặp mô hình**")
        st.dataframe(pd.DataFrame([{
            "Cặp mô hình": pair, "Chỉ mô hình đầu đúng": r["only_first"], "Chỉ mô hình sau đúng": r["only_second"],
            "p-value": num(r["p"], 4) if r["p"] >= 1e-4 else "< 0,0001", "Khác biệt ở mức 5%": "Có" if r["p"] < 0.05 else "Không"}
            for pair, r in data["mcnemar"].items()]), hide_index=True)
        st.caption("p-value chưa hiệu chỉnh cho 6 phép so sánh và giả định các ảnh độc lập. "
                   "Khoảng tin cậy của accuracy tính bằng bootstrap theo nhóm ảnh.")
        e = data["ensemble"]
        g, h = e["agree"], e["disagree"]
        st.markdown(f"**Gộp {ENSEMBLE}** (trung bình xác suất): accuracy {pct(e['acc'])}, macro F1 {pct(e['f1'])}, so với {e['best_single']} "
                    f"p {'< 0,001' if e['p_vs_best'] < 0.001 else '= ' + num(e['p_vs_best'], 3)}. Hai mô hình đồng ý ở {g['n']} ảnh, đúng {pct(g['correct'] / g['n'])}; "
                    f"bất đồng ở {h['n']} ảnh, chỉ đúng {pct(h['correct'] / h['n'])}.")
    with t2:
        a, c = st.columns(2, gap="large")
        m = a.selectbox("Mô hình", names, index=names.index(best), key="class-model", label_visibility="collapsed")
        f1_all = c.toggle("Xem F1 của cả 4 mô hình")
        a.markdown("**Confusion matrix (số ảnh)**")
        a.altair_chart(chart_confusion(models[m]["cm"]), width="stretch")
        pc = models[m]["per_class"]
        with c:
            if f1_all:
                show("f1.png", "F1 theo bệnh của cả 4 mô hình")
            else:
                st.markdown("**Chỉ số theo bệnh**")
                st.dataframe(pd.DataFrame({"Bệnh": NAMES, "Precision": [pct(v) for v in pc["precision"]],
                                           "Recall": [pct(v) for v in pc["recall"]], "F1": [pct(v) for v in pc["f1"]]}), hide_index=True)
    with t8:
        tab_sources(data)
    with t3:
        show("curves.png", "Trung bình 5 vòng trên tập validation")
    with t4:
        df = get_predictions()
        a, c = st.columns([2, 1], vertical_alignment="bottom")
        m = a.selectbox("Mô hình", names, index=names.index(best), key="error-model", label_visibility="collapsed")
        view = df[df["model"] == m]
        if c.toggle("Chỉ hiện ảnh dự đoán sai", value=True):
            view = view[~view["ok"]]
        st.dataframe(view.sort_values("conf", ascending=False).assign(conf=lambda v: v["conf"] * 100)
                     [["image", "source", "true", "pred", "conf"]], hide_index=True, height=270, column_config={
                         "image": "Ảnh", "source": "Nguồn", "true": "Nhãn thật", "pred": "Dự đoán",
                         "conf": st.column_config.ProgressColumn("Xác suất", format="%.0f%%", min_value=0, max_value=100)})
    with t7:
        if st.segmented_control("Hình", ["Ảnh sai", "Grad-CAM"], default="Ảnh sai", label_visibility="collapsed") == "Grad-CAM":
            show("gradcam.png", "Grad-CAM của ResNet-50: bốn ảnh đúng (trái), bốn ảnh sai (phải)")
        else:
            show("errors.png", f"Ảnh {best} dự đoán sai với xác suất cao nhất, mỗi nhóm một ảnh")
    with t5:
        a, c = st.columns(2, gap="large")
        with c:
            show("groups.png", "Ảnh trong cùng một nhóm")
        a.markdown("Nhiều ảnh chụp cùng một lá, cách nhau vài giây. Nếu chia ngẫu nhiên, ảnh của cùng một lá "
                    "nằm ở cả train lẫn test và làm accuracy cao hơn thực tế.")
        rs = data.get("random_split")
        if rs:
            a.dataframe(pd.DataFrame([{"Mô hình": m, "Accuracy khi chia theo nhóm": pct(models[m]["acc"]),
                                        "Accuracy khi chia ngẫu nhiên": pct(r["acc"]),
                                        "Chênh lệch (điểm %)": num((r["acc"] - models[m]["acc"]) * 100)}
                                       for m, r in rs.items()]), hide_index=True)
            a.caption("Các con số khác trong app đều dùng cách chia theo nhóm.")


# ---------- trang dữ liệu ----------
def page_data():
    st.title("Dữ liệu và phương pháp")
    left, right = st.columns(2, gap="large")
    data = get_metrics()
    left.markdown(
        f"- **Dữ liệu:** {num_vn(data['n'])} ảnh gốc từ 4 nguồn: "
        "[Rice Disease Dataset](https://www.kaggle.com/datasets/anshulm257/rice-disease-dataset), "
        "[Sethy và cộng sự](https://data.mendeley.com/datasets/fwcj7stb8r), "
        "[RiceLeafBD](https://data.mendeley.com/datasets/kx9rx8p2mz), "
        "[IoT-RiceMobileNet](https://huggingface.co/datasets/Project-AgML/rice_leaf_disease_classification_bd). "
        "Ba nguồn sau dùng giấy phép CC BY 4.0.\n"
        "- **Làm sạch:** bỏ ảnh đã tăng cường sẵn, bản xoay hoặc lật và ảnh trùng.\n"
        "- **Tiền xử lý:** đưa ảnh về 224×224 và chuẩn hóa theo ImageNet.\n"
        "- **Mô hình:** CNN huấn luyện từ đầu; ResNet-50, EfficientNet-B0 và ViT-S/16 fine-tune từ ImageNet.\n"
        "- **Đánh giá:** 5-fold theo nhóm ảnh, cân bằng nhãn và nguồn; mỗi vòng 3 phần train, 1 validation, 1 test.\n"
        "- **Trọng số trong app:** huấn luyện ở vòng 1; ảnh mẫu lấy từ phần test của vòng này.")
    left.dataframe(pd.DataFrame({"Nhãn": [f"{v} ({e})" for v, e in zip(NAMES, CLASSES)],
                                 **{SOURCE_VI[s]: r["counts"] for s, r in data["sources"].items()}, "Tổng": data["counts"]}), hide_index=True)
    with right:
        show("samples.png", "Ảnh trong bộ dữ liệu")
        show("preprocess.png", "Tiền xử lý và tăng cường dữ liệu")


# ---------- trang hỏi đáp ----------
QUESTIONS = ["Phân biệt đạo ôn và đốm nâu thế nào?", "Kết quả ảnh của tôi nghĩa là gì?", "Làm sao phòng bệnh khô vằn?",
             "Chụp ảnh thế nào để dự đoán tốt?"]


@st.cache_resource(max_entries=1, show_spinner="Đang nạp mô hình ngôn ngữ...")
def get_chat(path):
    return chat.ChatModel(path)


def chat_facts():
    """Số liệu của ứng dụng, viết thành câu để mô hình ngôn ngữ trích lại."""
    data = get_metrics()
    e, far, r = data["ensemble"], data["new_source"], data["ensemble"]["disagree"]
    return [
        f"Dữ liệu: {num_vn(data['n'])} ảnh từ 4 nguồn ({', '.join(SOURCE_VI[s] for s in data['sources'])}), đánh giá bằng 5-fold cross-validation theo nhóm ảnh.",
        "Accuracy 5-fold: " + "; ".join(f"{m} {pct(v['acc'])}" for m, v in data["models"].items()) + f"; gộp {ENSEMBLE} (mặc định) {pct(e['acc'])}.",
        "Tỷ lệ phát hiện đúng (recall) của mô hình gộp: " + "; ".join(f"{n} {pct(v)}" for n, v in zip(NAMES, e["per_class"]["recall"])) + ".",
        f"Với ảnh từ nguồn chưa từng học, accuracy chỉ {pct(far['acc'])}; ảnh tự chụp hoặc lấy trên mạng có thể sai nhiều, nhất là đạo ôn và cháy bìa lá.",
        f"Khi ResNet-50 và ViT-S/16 bất đồng, ứng dụng báo chưa kết luận được, vì khi đó kết quả gộp chỉ đúng {r['correct']}/{r['n']} ảnh.",
        "Ứng dụng chỉ biết 6 nhãn trên. Bệnh khác (ví dụ vàng lùn, tungro) hoặc ảnh không phải lá lúa vẫn bị xếp vào một trong 6 nhãn.",
        "Cách chụp tốt: một lá chiếm phần lớn khung hình, đủ nét, đủ sáng, chụp ngoài ruộng thay vì trên nền trắng.",
        "Entropy: 0 là chắc chắn hoàn toàn, 1 là mọi nhãn có xác suất ngang nhau. Grad-CAM: vùng đỏ là vùng ảnh hưởng nhiều nhất đến dự đoán.",
        "Tỷ lệ tổn thương được ước tính bằng ngưỡng màu, chưa đối chiếu với đo thủ công. Kết quả chỉ để tham khảo.",
    ]


def chat_setup():
    """Hướng dẫn cài đặt nếu còn thiếu. Trả về đường dẫn mô hình khi đã sẵn sàng."""
    if chat.runtime() is None:
        st.info("Mục này chạy mô hình ngôn ngữ ngay trên máy của bạn nên cần cài thêm thư viện, sau đó khởi động lại ứng dụng:")
        st.code("pip install -r requirements-chat.txt", language="bash")
        st.caption("Bản trực tuyến không bật phần này vì máy chủ miễn phí không đủ bộ nhớ. "
                   "Mục **Câu hỏi có sẵn** dùng được ngay, không cần cài thêm.")
        return None
    path = chat.model_path()
    if path is None:
        st.info(f"Cần tải mô hình {chat.MODEL_NAME} một lần (khoảng {num(chat.SIZE_GB)} GB). Sau đó có thể hỏi đáp không cần mạng.")
        if st.button("Tải mô hình", icon=":material/download:", type="primary"):
            try:
                with st.spinner("Đang tải, có thể mất vài phút. Hãy giữ trang này mở..."):
                    chat.download()
            except Exception as e:                  # mất mạng, hết dung lượng đĩa...
                st.error(f"Không tải được mô hình: {e}")
                return None
            st.rerun()
    return path


@st.cache_data
def get_faq():
    return faq.load()


def show_faq():
    """Câu hỏi soạn sẵn trong docs/HOI_DAP.md, không cần mô hình ngôn ngữ."""
    items = get_faq()
    left, right = st.columns([5, 7], gap="large")
    with left:
        a, b = st.columns(2)
        query = a.text_input("Tìm câu hỏi", placeholder="Tìm, ví dụ: đạo ôn bón đạm", label_visibility="collapsed")
        topic = b.selectbox("Chủ đề", list(dict.fromkeys(i["topic"] for i in items)), index=None,
                            placeholder=f"Tất cả chủ đề ({len(items)} câu)", label_visibility="collapsed")
        found = [i for i in items if topic in (None, i["topic"])]
        if query.strip():
            found = faq.search(found, query)
        if not found:
            st.info("Không có câu nào khớp. Hãy thử từ khóa ngắn hơn, ví dụ tên bệnh, hoặc bỏ chọn chủ đề.")
            return
        with st.container(height=480):
            # key đổi theo bộ lọc để câu khớp nhất luôn được chọn sẵn
            q = st.radio("Câu hỏi", [i["q"] for i in found], key=f"faq-{topic}-{query}", label_visibility="collapsed")
    item = next(i for i in found if i["q"] == q)
    with right.container(border=True):
        st.markdown(f"### {item['q']}\n:gray[:small[{item['topic']}]]\n\n{item['a']}")
    right.caption("Thông tin tham khảo chung. Hãy hỏi cán bộ kỹ thuật địa phương trước khi dùng thuốc hoặc xử lý ruộng.")


def page_chat():
    st.title("Hỏi đáp về bệnh lá lúa")
    ready, free = "Câu hỏi có sẵn", "Hỏi tự do"
    mode = st.segmented_control("Cách hỏi", [ready, free], default=ready, label_visibility="collapsed")
    if mode == free:
        show_chat()
    else:
        show_faq()


def show_chat():
    path = chat_setup()
    if path is None:
        return
    history = st.session_state.setdefault("chat", [])
    last = st.session_state.get("last-result")
    st.caption(f"{chat.MODEL_NAME} chạy trên máy này, câu hỏi không gửi ra ngoài. "
               + ("Trợ lý biết kết quả của ảnh gần nhất ở trang Dự đoán. " if last else "Phân tích một ảnh ở trang Dự đoán để hỏi về kết quả của ảnh đó. ")
               + "Câu trả lời có thể sai; hãy hỏi cán bộ kỹ thuật trước khi xử lý ruộng.")
    question = st.chat_input("Nhập câu hỏi...", max_chars=1000) or st.session_state.pop("suggested", None)
    if not history and not question:
        for col, q in zip(st.columns(len(QUESTIONS)), QUESTIONS):
            col.button(q, width="stretch", on_click=st.session_state.update, kwargs={"suggested": q})
    if question:
        history.append({"role": "user", "content": question})
    if history and st.button("Xóa hội thoại", icon=":material/delete:"):
        history.clear()
        st.rerun()
    for m in history:
        st.chat_message(m["role"]).markdown(m["content"])
    if not question:
        return
    said = []

    def keep(chunks):
        for c in chunks:
            said.append(c)
            yield c

    with st.chat_message("assistant"):
        try:
            model = get_chat(path)
            answer = keep(model.stream(chat.system_prompt(INFO, EN, chat_facts(), last), history))
            with st.spinner("Đang soạn câu trả lời..."):
                first = next(answer, "")
            st.write_stream(itertools.chain([first], answer))
        finally:                                    # giữ phần đã trả lời kể cả khi người dùng ngắt giữa chừng
            history.append({"role": "assistant", "content": "".join(said) or "(Chưa có câu trả lời. Hãy hỏi lại.)"})


# Giữ mỗi trang trong một màn hình: thu nhỏ khoảng cách, giới hạn chiều cao ảnh theo màn hình.
CSS = """<style>
.block-container{max-width:1700px;padding:3.85rem 1.5rem .25rem}
.block-container h1{font-size:1.35rem;padding:0 0 1rem}
.block-container h3{font-size:1.5rem;padding:0}
[data-testid=stVerticalBlock]{gap:.4rem}
[data-testid=stImage] img{max-height:42vh;object-fit:contain}
.st-key-preview [data-testid=stImage] img{max-height:28vh}
[data-testid=stMetricValue]{font-size:1.15rem}
[data-testid=stMetric]{height:auto;padding-top:.15rem;padding-bottom:.15rem}
.block-container [data-testid=stProgress]{margin-bottom:-.15rem}
[data-testid=stProgress] p{font-size:.82rem}
[data-testid=stFileUploaderDropzone]{padding:.4rem;min-height:0}
[data-testid=stFileUploaderDropzoneInstructions]{display:none}
</style>"""
st.set_page_config(page_title="Phân loại bệnh lá lúa", page_icon="🌾", layout="wide")
st.html(CSS)
st.navigation([st.Page(page_predict, title="Dự đoán", icon=":material/image_search:", default=True),
               st.Page(page_chat, title="Hỏi đáp", icon=":material/chat:", url_path="hoi-dap"),
               st.Page(page_results, title="Kết quả", icon=":material/bar_chart:", url_path="ket-qua"),
               st.Page(page_data, title="Dữ liệu và phương pháp", icon=":material/dataset:", url_path="du-lieu")], position="top").run()
