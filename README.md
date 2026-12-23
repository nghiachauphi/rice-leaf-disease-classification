# Phân loại bệnh trên lá lúa sử dụng học sâu

Phân loại ba bệnh bạc lá, đốm nâu và than lá từ ảnh lá lúa, so sánh CNN, ResNet-50, EfficientNet-B0 và ViT-S/16.

## Chạy ứng dụng web
Cần Python 3.11 trở lên. Trọng số đã có sẵn trong `weights/`, không cần tải dữ liệu hay huấn luyện.
```
pip install -r requirements.txt
streamlit run streamlit_app.py
```
Ứng dụng mở tại http://localhost:8501, gồm trang dự đoán (xác suất, độ bất định, độ ổn định, chất lượng ảnh, vùng tổn thương ước tính, so sánh mô hình, Grad-CAM và occlusion, xuất CSV), trang kết quả và trang dữ liệu.

Bản trực tuyến: https://rice-leaf-disease-classification-nhom2.streamlit.app

Đưa lên Streamlit Community Cloud: vào https://share.streamlit.io, chọn repo này, đặt Main file path là `streamlit_app.py` rồi bấm Deploy.

**Giới hạn:** mô hình học từ 120 ảnh nền trắng, không có lớp lá khỏe và sai phần lớn trên ảnh ngoài đồng. Kết quả chỉ để tham khảo.

Cách đọc, làm sạch và tiền xử lý ảnh: [docs/XU_LY_DU_LIEU.md](docs/XU_LY_DU_LIEU.md).

## Chuẩn bị để huấn luyện lại
1. Cài thư viện như trên. `requirements.txt` dùng bản PyTorch cho CPU; nếu có GPU, cài PyTorch theo https://pytorch.org.
2. Tải dataset Rice Leaf Diseases: https://doi.org/10.24432/C5R013
3. Giải nén vào thư mục `dataset/` (đặt cạnh `src/`), gồm 3 thư mục con: `Bacterial leaf blight`, `Brown spot`, `Leaf smut`.

## Huấn luyện và đánh giá (trong thư mục src)
```
python train.py --data ../dataset --out ../runs_new        # huấn luyện 4 mô hình, 5-fold; tự tải trọng số ImageNet
python evaluate.py --data ../dataset --runs ../runs        # bảng số liệu và biểu đồ trong báo cáo
python figures.py --data ../dataset                        # hình minh họa dữ liệu
python export_weights.py --data ../dataset --out ../weights   # tạo lại trọng số cho ứng dụng web
python predict.py --image la.jpg --model ViT-S/16 --ckpt ../runs_new/ViT-S-16_s0_f0.pt
```
Huấn luyện mất khoảng 70 phút trên CPU 2 nhân; máy có GPU sẽ tự dùng GPU.

`runs/` chứa kết quả dự đoán đã dùng trong báo cáo, nên chạy được `evaluate.py` mà không cần huấn luyện lại.
`weights/` chứa trọng số float16 của vòng 0 cho ứng dụng web, được huấn luyện lại nên có thể lệch nhẹ so với báo cáo; accuracy đo trên phần test nằm trong các file `.json` đi kèm. Trọng số đủ 5 vòng không kèm theo vì dung lượng lớn; `train.py` sẽ tạo lại. Chạy lại trên máy khác có thể lệch nhẹ.
`error_analysis.py` vẽ Grad-CAM và ảnh sai, cần file .pt trong `runs/`.

Kiểm tra trên ảnh ngoài đồng: thêm `--ext <thư mục Rice Disease Dataset>` vào lệnh train.py.

## Nguồn dữ liệu
Ảnh trong `samples/` và `results/` lấy từ Rice Leaf Diseases, UCI Machine Learning Repository, https://doi.org/10.24432/C5R013.
