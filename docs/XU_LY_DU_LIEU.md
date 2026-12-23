# Xử lý và tiền xử lý dữ liệu

Tài liệu này mô tả ảnh đi từ bộ dữ liệu Kaggle đến đầu vào của mô hình như thế nào. Mã nằm trong [`src/data.py`](../src/data.py) và [`src/make_splits.py`](../src/make_splits.py).

```
3.829 ảnh Kaggle, 6 nhãn
  │  load_folder    bỏ 2.931 ảnh aug_*, ảnh hỏng, 31 ảnh trùng; đưa về 224×224 RGB
  ▼
867 ảnh gốc
  │  make_splits    gom ảnh gần giống thành 431 nhóm, chia 5 phần theo nhóm → splits.csv
  │  folds          mỗi vòng: 3 phần train, 1 phần validation, 1 phần test
  ├─ train ──────────► TRAIN_TF  tăng cường ngẫu nhiên + chuẩn hóa
  └─ val, test, app ─► EVAL_TF   chỉ chuẩn hóa
  ▼
Tensor float32 (3, 224, 224) → mô hình
```

## 1. Dữ liệu gốc

[Rice Disease Dataset](https://www.kaggle.com/datasets/anshulm257/rice-disease-dataset) có 3.829 ảnh lá lúa chụp ngoài ruộng, chia 6 nhãn. Phần lớn (76,5%) là ảnh tác giả đã tăng cường sẵn, tên bắt đầu bằng `aug_`.

| Số | Thư mục | Tên tiếng Việt | Tổng | Ảnh `aug_` | Ảnh gốc | Sau khi bỏ trùng |
|---|---|---|---|---|---|---|
| 0 | `Bacterial Leaf Blight` | Bạc lá | 636 | 547 | 89 | 89 |
| 1 | `Brown Spot` | Đốm nâu | 646 | 496 | 150 | 141 |
| 2 | `Healthy Rice Leaf` | Lá khỏe | 653 | 466 | 187 | 184 |
| 3 | `Leaf Blast` | Đạo ôn | 634 | 526 | 108 | 93 |
| 4 | `Leaf scald` | Cháy bìa lá | 628 | 552 | 76 | 76 |
| 5 | `Sheath Blight` | Khô vằn | 632 | 344 | 288 | 284 |
| | **Tổng** | | **3.829** | **2.931** | **898** | **867** |

Tên thư mục chính là nhãn. Thứ tự trong biến `CLASSES` quyết định số thứ tự của nhãn.

## 2. Đọc và làm sạch: `load_folder`

1. **Bỏ ảnh `aug_*`.** Đây là bản biến đổi của ảnh gốc, nhưng tên file không cho biết của ảnh nào. Nếu giữ lại, bản biến đổi của một ảnh test có thể nằm trong tập train. Việc tăng cường được làm lại lúc huấn luyện, chỉ trên tập train (mục 5).
2. **Bỏ ảnh hỏng** không giải mã được. Bộ này không có ảnh hỏng.
3. **Bỏ ảnh trùng** bằng mã MD5 của file: 31 ảnh, chủ yếu là các file có chữ `Copy` trong tên.
4. **Đưa về 224×224** bằng `INTER_AREA` và đổi BGR sang RGB. Tỷ lệ khung hình không được giữ: ảnh gốc phần lớn 1200×1600 nên bị co theo chiều dọc.

Ảnh được dùng nguyên khung hình, không cắt nền, vì nền ruộng cũng màu xanh nên không tách lá đáng tin cậy bằng ngưỡng màu.

## 3. Gom nhóm ảnh gần giống: `make_splits.py`

Nhiều ảnh chụp cùng một lá, cách nhau vài giây. MD5 không bắt được vì các file khác nhau từng byte.

![Ảnh trong cùng một nhóm](../results/groups.png)

Nếu chia ngẫu nhiên, mô hình được kiểm tra trên lá đã thấy khi huấn luyện và accuracy cao giả. Vì vậy hai ảnh được xếp vào cùng nhóm khi thỏa **một trong hai** điều kiện:

- Độ tương đồng cosine giữa hai vector đặc trưng (EfficientNet-B0 học trên ImageNet) ≥ 0,92. Ngưỡng này được chọn sau khi xem các cặp ảnh ở nhiều mức: từ khoảng 0,95 hầu hết là cùng một lá, còn quanh 0,90 bắt đầu lẫn các lá khác nhau.
- Thời điểm chụp ghi trong tên file cách nhau ≤ 10 giây. Chỉ 370/867 ảnh có thông tin này.

Quan hệ có tính bắc cầu: A giống B, B giống C thì cả ba vào một nhóm. Kết quả là 431 nhóm, nhóm lớn nhất có 62 ảnh.

**Lưu ý về nhãn:** 12 nhóm (156 ảnh) chứa ảnh mang nhãn khác nhau dù rất giống nhau hoặc chụp gần như cùng lúc. Có thể lá mắc nhiều bệnh, các lá khác nhau được chụp liền nhau, hoặc nhãn chưa chính xác. Nhãn được giữ nguyên như bộ gốc.

## 4. Chia dữ liệu: `folds`

`StratifiedGroupKFold` chia 431 nhóm thành 5 phần, vừa giữ mỗi nhóm trong đúng một phần, vừa giữ tỷ lệ nhãn gần bằng nhau. Kết quả lưu trong [`src/splits.csv`](../src/splits.csv) để ai chạy lại cũng dùng đúng cách chia này.

| Phần | Bạc lá | Đốm nâu | Lá khỏe | Đạo ôn | Cháy bìa lá | Khô vằn | Tổng |
|---|---|---|---|---|---|---|---|
| 0 | 26 | 28 | 36 | 31 | 15 | 56 | 192 |
| 1 | 16 | 28 | 37 | 16 | 15 | 57 | 169 |
| 2 | 16 | 29 | 37 | 15 | 15 | 57 | 169 |
| 3 | 16 | 28 | 37 | 16 | 15 | 57 | 169 |
| 4 | 15 | 28 | 37 | 15 | 16 | 57 | 168 |

Ở vòng thứ i: phần i làm test, phần kế tiếp làm validation (chọn epoch), ba phần còn lại làm train (506–530 ảnh). Sau 5 vòng, mỗi ảnh được dự đoán đúng một lần bởi mô hình chưa từng thấy ảnh đó hay ảnh cùng nhóm.

**Lớp mất cân bằng:** khô vằn có 284 ảnh, cháy bìa lá chỉ 76. Hàm mất mát dùng trọng số tỷ lệ nghịch với số ảnh của lớp trong tập train, và báo cáo kèm Macro F1 bên cạnh accuracy.

## 5. Tăng cường dữ liệu: `TRAIN_TF`

Chỉ áp dụng cho tập train. Mỗi epoch, ảnh được biến đổi ngẫu nhiên lại nên mô hình thấy một phiên bản khác.

| Phép biến đổi | Tham số | Mục đích |
|---|---|---|
| `RandomResizedCrop` | diện tích 70–100%, tỷ lệ 0,8–1,25 | vị trí và cỡ vết bệnh thay đổi |
| `RandomHorizontalFlip`, `RandomVerticalFlip` | xác suất 50% mỗi phép | hướng lá không ảnh hưởng đến bệnh |
| `RandomRotation` | ±15°, phần trống tô màu trung bình ImageNet | lá nghiêng |
| `ColorJitter` | sáng, tương phản, bão hòa ±20%; sắc độ ±0,02 | ánh sáng và máy ảnh khác nhau |

Sắc độ chỉ thay đổi rất ít vì màu là dấu hiệu quan trọng để phân biệt bệnh.

![Tăng cường dữ liệu](../results/preprocess.png)

## 6. Chuẩn hóa

Cả `TRAIN_TF` và `EVAL_TF` kết thúc bằng `ToTensor` (đưa về 0–1, thứ tự kênh–cao–rộng) và `Normalize`: trừ trung bình (0,485; 0,456; 0,406) rồi chia độ lệch chuẩn (0,229; 0,224; 0,225) của ImageNet cho ba kênh R, G, B. Ba mô hình pretrained đã học với cách chuẩn hóa này.

## 7. Khi dự đoán ảnh mới

`src/predict.py` và ứng dụng web dùng đúng các bước trên: đọc ảnh → 224×224 RGB → `EVAL_TF`.

Ứng dụng web còn tính thêm một số chỉ số trong [`src/analysis.py`](../src/analysis.py). Các chỉ số này **không** ảnh hưởng đến dự đoán:

| Chỉ số | Cách tính |
|---|---|
| Độ nét | phương sai Laplacian của ảnh xám, cạnh dài tối đa 800 px |
| Độ sáng | trung bình kênh V trong HSV |
| Viền trắng | tỷ lệ điểm trắng (S < 60, V > 120) trong dải 4% quanh mép ảnh; từ 30% trở lên thì cảnh báo, vì mô hình học từ ảnh ngoài ruộng |
| Ổn định khi lật | số bản trong 4 bản (gốc, lật ngang, lật dọc, lật cả hai) cho cùng dự đoán |

### Phân vùng tổn thương: `segment`

1. **Xác định phiến lá.** Người dùng khoanh quanh lá trên ảnh. Nếu không khoanh: ảnh nền trắng được tách bằng độ bão hòa màu; ảnh ngoài ruộng chỉ được gợi ý vùng đổi màu gần tâm bằng GrabCut và **không** tính tỷ lệ, vì cách tự động này hay dính nền.
2. **Phân loại từng điểm ảnh** theo kênh a* của không gian màu LAB (xanh lục ↔ đỏ): hoại tử khi a* > 136, hoặc nhạt màu (S < 65) và a* > 118; úa vàng khi a* > 121; còn lại là xanh. Thanh "Độ nhạy" dịch các ngưỡng này.
3. **Tính tỷ lệ** hoại tử và úa vàng trên diện tích lá.

Đây là ước tính bằng ngưỡng màu, chưa được đối chiếu với nhãn vẽ tay. Bộ dữ liệu không có nhãn phân vùng nên không huấn luyện được mô hình phân đoạn.
