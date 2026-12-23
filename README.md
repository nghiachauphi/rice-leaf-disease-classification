# Phân loại bệnh trên lá lúa sử dụng học sâu

Nhận dạng 6 nhãn từ ảnh lá lúa chụp ngoài ruộng: bạc lá, đốm nâu, lá khỏe, đạo ôn, cháy bìa lá và khô vằn. So sánh bốn mô hình CNN, ResNet-50, EfficientNet-B0 và ViT-S/16.

Bản trực tuyến: https://rice-leaf-disease-classification-nhom2.streamlit.app

## Chạy ứng dụng web
Cần Python 3.11 trở lên. Trọng số đã có sẵn trong `weights/`, không cần tải dữ liệu hay huấn luyện.
```
pip install -r requirements.txt
streamlit run streamlit_app.py
```
Ứng dụng mở tại http://localhost:8501, gồm:
- **Dự đoán:** tải ảnh, dán ảnh bằng Ctrl+V, chụp ảnh hoặc dùng ảnh mẫu. Có xác suất, độ bất định, độ ổn định, phân vùng tổn thương, dự đoán riêng một lá đã khoanh, so sánh mô hình, Grad-CAM cho cả 4 mô hình, occlusion và xuất CSV.
  Mặc định ứng dụng gộp ResNet-50 và ViT-S/16 (accuracy 5-fold 77,5%). Khi hai mô hình bất đồng, ứng dụng báo "Chưa kết luận được".
- **Kết quả:** số liệu và biểu đồ thực nghiệm.
- **Dữ liệu và phương pháp.**

Đưa lên Streamlit Community Cloud: vào https://share.streamlit.io, chọn repo này, đặt Main file path là `streamlit_app.py` rồi bấm Deploy.

**Giới hạn:** mô hình chỉ biết 6 nhãn trên và học từ 867 ảnh. Tỷ lệ tổn thương là ước tính theo màu. Kết quả chỉ để tham khảo.

## Huấn luyện lại
Cách đọc, làm sạch và chia dữ liệu: [docs/XU_LY_DU_LIEU.md](docs/XU_LY_DU_LIEU.md).

1. Tải [Rice Disease Dataset](https://www.kaggle.com/datasets/anshulm257/rice-disease-dataset) từ Kaggle (khoảng 1 GB) và giải nén vào `dataset_kaggle/`, để có `dataset_kaggle/Rice_Leaf_AUG/<6 thư mục nhãn>`. Bộ dữ liệu không ghi rõ giấy phép nên không đưa vào repo. Repo chỉ có 6 ảnh mẫu thu nhỏ trong `samples/` và các hình minh họa trong `results/` lấy từ bộ này.
2. `requirements.txt` cài PyTorch bản CPU. Nếu có GPU, cài PyTorch theo https://pytorch.org.
3. Chạy trong thư mục `src`:
```
python make_splits.py --data ../dataset_kaggle/Rice_Leaf_AUG         # gom nhóm và chia 5 phần (đã có sẵn splits.csv)
python train.py --data ../dataset_kaggle/Rice_Leaf_AUG --out ../runs # huấn luyện 4 mô hình, 5-fold
python evaluate.py --runs ../runs --random ../runs_random            # bảng số liệu và biểu đồ
python figures.py --data ../dataset_kaggle/Rice_Leaf_AUG             # hình minh họa dữ liệu
python error_analysis.py --data ../dataset_kaggle/Rice_Leaf_AUG      # Grad-CAM và ảnh sai, cần file .pt trong runs/
python export_weights.py --runs ../runs --out ../weights             # trọng số float16 cho ứng dụng web
python predict.py --image la.jpg --model ViT-S/16 --ckpt ../weights/ViT-S-16.pt
```
`runs/` và `runs_random/` chứa sẵn kết quả dự đoán (`.npz`), nên chạy được `evaluate.py` mà không cần ảnh hay huấn luyện lại. File `.pt` trong `runs/` không kèm theo vì dung lượng lớn. `weights/` là trọng số của vòng 1. Huấn luyện lại trên máy khác có thể cho kết quả lệch nhẹ.
