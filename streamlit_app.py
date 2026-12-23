"""Giao diện web phân loại bệnh trên lá lúa.

streamlit run streamlit_app.py
"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import streamlit as st
import torch

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from data import CLASSES, EVAL_TF, SIZE, crop_leaf  # noqa: E402
from gradcam import LAYER, gradcam, load, overlay  # noqa: E402
from models import MODELS  # noqa: E402

VI = dict(zip(CLASSES, ["Bạc lá", "Đốm nâu", "Than lá"]))
SIGNS = {
    "Bacterial leaf blight": "Vết bệnh dạng sọc dài, màu vàng đến trắng xám, thường bắt đầu từ mép hoặc chóp lá.",
    "Brown spot": "Đốm tròn hoặc bầu dục màu nâu, tâm có thể xám, thường có quầng vàng.",
    "Leaf smut": "Nhiều đốm nhỏ màu đen, hơi nổi, hình góc cạnh, rải rác trên phiến lá.",
}
WEIGHTS, RESULTS, SAMPLES = ROOT / "weights", ROOT / "results", ROOT / "samples"


def slug(name):
    return name.replace("/", "-")


@st.cache_resource(max_entries=1, show_spinner="Đang nạp mô hình...")   # giữ 1 mô hình để tiết kiệm RAM
def get_model(name):
    return load(name, WEIGHTS / f"{slug(name)}.pt")


@st.cache_data
def get_metrics():
    return json.loads((RESULTS / "metrics.json").read_text(encoding="utf-8"))


def pct(v):
    return f"{v * 100:.1f}%".replace(".", ",")


def preprocess(raw, crop):
    """Các bước giống src/predict.py. Trả về (ảnh gốc, ảnh 224x224) dạng RGB, hoặc None nếu ảnh hỏng."""
    img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR) if raw else None
    if img is None:
        return None
    x = cv2.resize(crop_leaf(img) if crop else img, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB), cv2.cvtColor(x, cv2.COLOR_BGR2RGB)


def classify(name, x, explain):
    """Trả về (xác suất 3 lớp, ảnh Grad-CAM hoặc None)."""
    model = get_model(name)
    if explain:
        cam, p, _ = gradcam(name, model, x)
        return p, overlay(x, cam)
    with torch.no_grad():
        return model(EVAL_TF(x)[None]).softmax(1)[0].numpy(), None


def page_predict():
    st.title("Phân loại bệnh trên lá lúa")
    st.write("Chọn hoặc tải lên ảnh một lá lúa để nhận dạng bệnh bạc lá, đốm nâu hoặc than lá.")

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
        explain = st.toggle("Hiện Grad-CAM", value=name in LAYER, disabled=name not in LAYER, key=f"cam-{name}",
                            help="Vùng ảnh ảnh hưởng nhiều nhất đến dự đoán. Không hỗ trợ ViT.")

    samples = sorted(SAMPLES.glob("*.jpg"))
    sources = ["Tải ảnh lên", "Chụp ảnh"] + (["Ảnh mẫu"] if samples else [])
    source = st.segmented_control("Nguồn ảnh", sources, default=sources[-1]) or sources[-1]
    if source == "Ảnh mẫu":
        raw = st.selectbox("Ảnh mẫu", samples, format_func=lambda p: VI.get(p.stem, p.stem)).read_bytes()
    else:
        f = (st.file_uploader("Ảnh lá lúa", type=["jpg", "jpeg", "png"]) if source == "Tải ảnh lên"
             else st.camera_input("Chụp một lá lúa trên nền trắng"))
        if f is None:
            return
        raw = f.getvalue()

    images = preprocess(raw, crop)
    if images is None:
        st.error("Không đọc được ảnh. Hãy thử file JPG hoặc PNG khác.")
        return
    original, x = images
    p, cam = classify(name, x, explain and name in LAYER)
    top = CLASSES[int(p.argmax())]

    left, right = st.columns([3, 2], gap="large")
    with left:
        st.image(original, caption="Ảnh gốc", width="stretch")
        cols = st.columns(2)
        cols[0].image(x, caption="Ảnh đưa vào mô hình", width="stretch")
        if cam is not None:
            cols[1].image(cam, caption="Grad-CAM (đỏ: ảnh hưởng nhiều)", width="stretch")
    with right:
        st.metric("Dự đoán", VI[top], f"xác suất {pct(float(p.max()))}", delta_color="off", delta_arrow="off")
        st.caption(f"{top}. {SIGNS[top]}")
        for i in p.argsort()[::-1]:
            st.progress(float(np.clip(p[i], 0, 1)), text=f"{VI[CLASSES[i]]}: {pct(float(p[i]))}")
        if p.max() < 0.6:
            st.warning("Mô hình không chắc chắn về ảnh này.")

    st.info("Mô hình chỉ biết 3 bệnh, không có lớp lá khỏe, nên ảnh nào cũng được gán vào một trong ba bệnh. "
            "Mô hình học từ 120 ảnh nền trắng và sai phần lớn trên ảnh chụp ngoài đồng. "
            "Kết quả chỉ để tham khảo, không thay cho chẩn đoán của cán bộ kỹ thuật.")


def page_results():
    st.title("Kết quả thực nghiệm")
    data = get_metrics()
    st.write("Đánh giá 5-fold cross-validation trên 120 ảnh Rice Leaf Diseases (UCI), mỗi lớp 40 ảnh.")
    rows = [{"Mô hình": m, "Accuracy": pct(r["acc"]), "Khoảng tin cậy 95%": f"{pct(r['ci'][0])} – {pct(r['ci'][1])}",
             "Macro F1": pct(r["f1"]), "AUC": f"{r['auc']:.3f}".replace(".", ","),
             "Tham số (triệu)": f"{r['params'] / 1e6:.2f}".replace(".", ","),
             "Ảnh ngoài đồng": pct(r["ext"]["acc"]) if "ext" in r else "–"}
            for m, r in data["models"].items()]
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    st.caption("Ảnh ngoài đồng: accuracy khi gộp 5 mô hình trên 230 ảnh từ một bộ dữ liệu khác (bạc lá và đốm nâu).")

    figures = [("Confusion matrix", "confusion.png"), ("F1 theo từng bệnh", "f1.png"),
               ("Quá trình huấn luyện", "curves.png"), ("Grad-CAM của ResNet-50", "gradcam.png"),
               ("Các ảnh ViT-S/16 dự đoán sai", "errors.png"), ("Ảnh phòng chụp và ảnh ngoài đồng", "domain.png")]
    for title, file in figures:
        if (RESULTS / file).exists():
            st.subheader(title)
            st.image(str(RESULTS / file), width="stretch")

    st.subheader("Dự đoán từng ảnh")
    df = pd.read_csv(RESULTS / "predictions.csv", encoding="utf-8-sig")
    name = st.selectbox("Mô hình", list(data["models"]), index=len(data["models"]) - 1)
    view = df[["image", "true", name]]
    if st.toggle("Chỉ hiện ảnh dự đoán sai"):
        view = view[[not q.startswith(t) for t, q in zip(view["true"], view[name])]]
    st.dataframe(view.rename(columns={"image": "Ảnh", "true": "Nhãn thật", name: "Dự đoán (xác suất)"}), hide_index=True)


def page_data():
    st.title("Dữ liệu và phương pháp")
    st.subheader("Ảnh trong bộ dữ liệu")
    st.image(str(RESULTS / "samples.png"), width="stretch")
    st.subheader("Tiền xử lý và tăng cường dữ liệu")
    st.image(str(RESULTS / "preprocess.png"), width="stretch")
    st.markdown(
        "- **Dữ liệu:** Rice Leaf Diseases, UCI Machine Learning Repository, "
        "[doi.org/10.24432/C5R013](https://doi.org/10.24432/C5R013).\n"
        "- **Tiền xử lý:** cắt khung bao quanh phiến lá, đưa về 224×224.\n"
        "- **Mô hình:** CNN huấn luyện từ đầu; ResNet-50, EfficientNet-B0 và ViT-S/16 fine-tune từ ImageNet.\n"
        "- **Đánh giá:** 5-fold phân tầng, mỗi vòng 72 ảnh train, 24 validation, 24 test.\n"
        "- **Trọng số trong app:** huấn luyện ở vòng 0; ảnh mẫu lấy từ phần test của vòng này.")


st.set_page_config(page_title="Phân loại bệnh lá lúa", page_icon="🌾", layout="wide")
st.navigation([st.Page(page_predict, title="Dự đoán", icon=":material/image_search:", default=True),
               st.Page(page_results, title="Kết quả", icon=":material/bar_chart:", url_path="ket-qua"),
               st.Page(page_data, title="Dữ liệu và phương pháp", icon=":material/dataset:", url_path="du-lieu")]).run()
