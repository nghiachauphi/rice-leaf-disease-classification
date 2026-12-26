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
  Mặc định ứng dụng gộp ResNet-50 và ViT-S/16 (accuracy 5-fold 87,4%; trên nguồn ảnh chưa từng học chỉ 53,3%). Khi hai mô hình bất đồng, ứng dụng báo "Chưa kết luận được".
- **Hỏi đáp:** 154 câu hỏi có sẵn câu trả lời về bệnh lúa, cách dùng ứng dụng và từng mục của báo cáo, tìm theo từ khóa hoặc chủ đề, dùng được ngay trên máy và bản trực tuyến. Nội dung nằm trong [docs/HOI_DAP.md](docs/HOI_DAP.md). Mục **Hỏi tự do** cần cài thêm, xem bên dưới.
- **Kết quả:** số liệu và biểu đồ thực nghiệm.
- **Dữ liệu và phương pháp.**

### Bật mục Hỏi tự do
Mục này chạy mô hình ngôn ngữ Qwen3.5-4B (giấy phép Apache 2.0) ngay trên máy, câu hỏi không gửi ra ngoài.
```
pip install -r requirements-chat.txt
```
Khởi động lại ứng dụng, mở trang **Hỏi đáp**, chọn **Hỏi tự do** và bấm **Tải mô hình** (khoảng 2,7 GB, chỉ tải một lần). Nên có ít nhất 8 GB RAM. Mặc định chạy bằng CPU; nếu có GPU, đổi `cpu` thành `vulkan` trong `requirements-chat.txt` trước khi cài để trả lời nhanh hơn. Bản trực tuyến không bật phần này vì máy chủ miễn phí không đủ bộ nhớ.

Câu trả lời dựa trên thông tin bệnh và số liệu có sẵn trong ứng dụng, nhưng mô hình nhỏ vẫn có thể trả lời sai. Mã nằm trong [`src/chat.py`](src/chat.py).

Đưa lên Streamlit Community Cloud: vào https://share.streamlit.io, chọn repo này, đặt Main file path là `streamlit_app.py` rồi bấm Deploy.

**Giới hạn:** mô hình chỉ biết 6 nhãn trên và học từ 2.516 ảnh. Với ảnh từ nguồn khác (tự chụp, lấy trên mạng), kết quả sai nhiều, nhất là đạo ôn và cháy bìa lá. Tỷ lệ tổn thương là ước tính theo màu. Kết quả chỉ để tham khảo.

## Dữ liệu
| Nguồn | Số ảnh dùng | Giấy phép | Thư mục |
|---|---|---|---|
| [Rice Disease Dataset](https://www.kaggle.com/datasets/anshulm257/rice-disease-dataset) (Kaggle) | 867 | không ghi rõ | `dataset_kaggle/Rice_Leaf_AUG/` |
| [Sethy và cộng sự, 2020](https://data.mendeley.com/datasets/fwcj7stb8r) ([bài báo](https://doi.org/10.1016/j.compag.2020.105527)) | 204 | CC BY 4.0 | `dataset_ngoai/sethy/` |
| [RiceLeafBD](https://data.mendeley.com/datasets/kx9rx8p2mz) (Rimi và cộng sự, 2025) | 925 | CC BY 4.0 | `dataset_ngoai/riceleafbd/` |
| [IoT-RiceMobileNet](https://huggingface.co/datasets/Project-AgML/rice_leaf_disease_classification_bd) (Masud và cộng sự, 2026) | 520 | CC BY 4.0 | `dataset_ngoai/iot/` |
| [Rice Leaf Diseases](https://archive.ics.uci.edu/dataset/486/rice+leaf+diseases) (UCI) | 80, chỉ để kiểm tra | CC BY 4.0 | `dataset_ngoai/uci/` |

Repo có sẵn 1.729 ảnh trong `dataset_ngoai/` (376 MB): các ảnh đã dùng của Sethy, RiceLeafBD, IoT-RiceMobileNet và UCI. Đây là một phần của các bộ gốc, thuộc về các tác giả nêu trong bảng, đăng lại theo giấy phép [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Nội dung ảnh giữ nguyên; riêng ảnh IoT-RiceMobileNet được xuất từ file parquet và đặt lại tên. Bộ Kaggle không kèm theo vì chưa rõ giấy phép, cần tải từ liên kết trong bảng.

Thư mục `samples/` có 6 ảnh mẫu đã thu nhỏ (khô vằn từ Kaggle, đạo ôn từ Sethy, bạc lá và lá khỏe từ RiceLeafBD, đốm nâu và cháy bìa lá từ IoT-RiceMobileNet).

## Huấn luyện lại
Cách đọc, làm sạch và chia dữ liệu: [docs/XU_LY_DU_LIEU.md](docs/XU_LY_DU_LIEU.md).

1. Tải bộ Kaggle ở bảng trên và giải nén vào `dataset_kaggle/`. Như vậy là đủ để chạy `train.py` với `splits.csv` có sẵn. Chỉ khi muốn chạy lại `make_splits.py` từ đầu mới cần tải đủ các bộ gốc. Thư mục con của từng nhãn được khai báo trong `SOURCES` ở [`src/data.py`](src/data.py). Riêng IoT-RiceMobileNet là một file parquet: xuất ảnh ở dòng thứ n (tính từ 0) thành `dataset_ngoai/iot/<nhãn>/<n, 4 chữ số>.jpg`.
2. `requirements.txt` cài PyTorch bản CPU. Nếu có GPU, cài PyTorch theo https://pytorch.org.
3. Chạy trong thư mục `src`:
```
python make_splits.py                                                # loại ảnh trùng, gom nhóm, chia 5 phần (đã có sẵn splits.csv)
python train.py --out ../runs                                        # huấn luyện 4 mô hình, 5-fold
python train.py --out ../runs_random --models ViT-S/16 --random-split                  # đối chứng: chia ngẫu nhiên
python train.py --out ../runs_newsource --models ResNet-50 ViT-S/16 --hold-out iot     # thử trên nguồn chưa từng học
python evaluate.py --runs ../runs --random ../runs_random --new-source ../runs_newsource   # bảng số liệu và biểu đồ
python figures.py                                                    # hình minh họa dữ liệu
python error_analysis.py                                             # Grad-CAM và ảnh sai, cần file .pt trong runs/
python export_weights.py --runs ../runs --out ../weights             # trọng số float16 cho ứng dụng web
python predict.py --image la.jpg --model ViT-S/16 --ckpt ../weights/ViT-S-16.pt
```
`runs/`, `runs_random/` và `runs_newsource/` chứa sẵn kết quả dự đoán (`.npz`), nên chạy được `evaluate.py` mà không cần ảnh hay huấn luyện lại. `runs_newsource/kaggle_only.npz` là dự đoán của phiên bản trước, chỉ học từ bộ Kaggle, dùng để so sánh. File `.pt` trong các thư mục này không kèm theo vì dung lượng lớn. `weights/` là trọng số của vòng 1. Huấn luyện lại trên máy khác có thể cho kết quả lệch nhẹ.
