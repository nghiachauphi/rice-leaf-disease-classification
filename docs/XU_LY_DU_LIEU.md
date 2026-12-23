# Xử lý và tiền xử lý dữ liệu

Tài liệu này mô tả ảnh đi từ thư mục `dataset/` đến đầu vào của mô hình như thế nào. Phần lớn mã nằm trong [`src/data.py`](../src/data.py).

```
Ảnh gốc (JPG/PNG)
  │  load_folder   đọc file, bỏ ảnh hỏng và ảnh trùng
  │  crop_leaf     cắt khung quanh phiến lá
  │  resize        224×224, đổi BGR sang RGB
  ▼
Mảng uint8 (120, 224, 224, 3) trong RAM
  │  folds         chia 5-fold phân tầng: 72 train / 24 validation / 24 test
  ├─ train ──────────► TRAIN_TF  tăng cường ngẫu nhiên + chuẩn hóa
  └─ val, test, app ─► EVAL_TF   chỉ chuẩn hóa
  ▼
Tensor float32 (3, 224, 224) → mô hình
```

## 1. Dữ liệu gốc

Bộ Rice Leaf Diseases của UCI (https://doi.org/10.24432/C5R013), 120 ảnh lá lúa, chia đều 3 lớp.

| Nhãn | Thư mục | Tên tiếng Việt | Số ảnh | Kích thước ảnh |
|---|---|---|---|---|
| 0 | `Bacterial leaf blight` | Bạc lá | 40 | cả 40 ảnh 3081×897 |
| 1 | `Brown spot` | Đốm nâu | 40 | 21 ảnh 3081×897, còn lại nhiều cỡ, nhỏ nhất 286×92 |
| 2 | `Leaf smut` | Than lá | 40 | 24 ảnh 3081×897, còn lại nhiều cỡ, từ 250×200 đến 4160×2340 |

Tên thư mục chính là nhãn, và thứ tự trong biến `CLASSES` quyết định số thứ tự của nhãn. Phần lớn ảnh có nền trắng.

**Lưu ý:** kích thước và nguồn ảnh không đều giữa các lớp. Mọi ảnh bạc lá đều cùng một cỡ, còn hai lớp kia có thêm ảnh từ nguồn khác. Mô hình có thể học một phần từ khác biệt về nguồn ảnh thay vì chỉ học dấu hiệu bệnh.

## 2. Đọc và làm sạch: `load_folder`

Với mỗi file trong từng thư mục lớp, theo thứ tự tên:

1. Chỉ nhận đuôi `.jpg`, `.jpeg`, `.png`.
2. Đọc byte rồi giải mã bằng `cv2.imdecode`. Cách này đọc được cả đường dẫn có dấu tiếng Việt trên Windows.
3. Bỏ ảnh không giải mã được.
4. Tính mã MD5 của file và bỏ file trùng. Nếu để lại, một ảnh có thể nằm ở cả train lẫn test và làm kết quả đẹp giả. MD5 chỉ bắt được file giống hệt từng byte, không bắt được ảnh gần giống.
5. Cắt nền, đổi cỡ, chuyển sang RGB (mục 3).

Hàm trả về mảng ảnh `X`, mảng nhãn `y` và danh sách đường dẫn. Với bộ UCI, cả 120 ảnh đều được giữ lại.

## 3. Tiền xử lý cố định

Các bước này áp dụng giống nhau cho mọi ảnh, cả khi huấn luyện và khi dự đoán.

### 3.1. Cắt nền theo phiến lá: `crop_leaf`

Ảnh gốc rất dài và nhiều nền trắng. Nếu thu nhỏ ngay, vết bệnh sẽ còn rất ít điểm ảnh.

1. Tạo bản thu nhỏ rộng tối đa 800 px để tính nhanh.
2. Chuyển sang HSV và giữ các điểm có độ bão hòa S > 60. Nền trắng có S thấp nên bị loại.
3. Làm sạch nhiễu bằng phép mở hình thái học (morphological opening) với cửa sổ 5×5.
4. Tìm các vùng liền nhau và lấy vùng lớn nhất làm phiến lá.
5. Nếu vùng này nhỏ hơn 3% diện tích ảnh thì giữ nguyên ảnh, vì có thể đã nhận nhầm.
6. Lấy khung chữ nhật quanh lá, nới 3% mỗi phía, quy đổi về tọa độ ảnh gốc rồi cắt.

Hàm chỉ cắt khung, không xóa nền bên trong khung. Trên bộ UCI, ảnh sau khi cắt còn khoảng 50–60% diện tích (trung vị của từng lớp).

**Giới hạn:** cách này dựa vào nền trắng. Với ảnh ngoài đồng, nền xanh cũng có độ bão hòa cao nên thường không tách được lá.

### 3.2. Đổi cỡ và hệ màu

- Đổi về 224×224 bằng `INTER_AREA`, phù hợp khi thu nhỏ ảnh. Tỷ lệ khung hình **không** được giữ, nên lá dài bị co theo chiều ngang.
- Đổi BGR (mặc định của OpenCV) sang RGB, vì trọng số ImageNet dùng RGB.

Hình minh họa các bước (ảnh d, e, f là tăng cường dữ liệu ở mục 5):

![Các bước tiền xử lý](../results/preprocess.png)

## 4. Chia dữ liệu: `folds`

Dùng `StratifiedKFold` với 5 phần, có xáo trộn, `random_state` bằng seed (mặc định 0). Ở vòng thứ i:

| Tập | Lấy từ | Số ảnh | Mỗi lớp |
|---|---|---|---|
| Test | phần i | 24 | 8 |
| Validation | phần i+1 (quay vòng) | 24 | 8 |
| Train | 3 phần còn lại | 72 | 24 |

- **Phân tầng** giữ tỷ lệ ba lớp bằng nhau trong mọi tập.
- **Validation** dùng để chọn epoch có loss thấp nhất. **Test** chỉ dùng một lần, sau khi đã chọn xong.
- Sau 5 vòng, mỗi ảnh được dự đoán đúng một lần bởi mô hình chưa từng thấy nó.

Cắt nền và đổi cỡ được làm trước khi chia, nhưng không gây rò rỉ dữ liệu: mỗi ảnh được xử lý riêng, không dùng thống kê từ ảnh khác.

## 5. Tăng cường dữ liệu: `TRAIN_TF`

Chỉ áp dụng cho tập train. Mỗi lần đọc, ảnh được biến đổi ngẫu nhiên lại, nên qua mỗi epoch mô hình thấy một phiên bản khác. Số ảnh gốc vẫn là 72.

| Phép biến đổi | Tham số | Mục đích |
|---|---|---|
| `RandomResizedCrop` | diện tích 70–100%, tỷ lệ 0,8–1,25 | vị trí và cỡ vết bệnh thay đổi |
| `RandomHorizontalFlip`, `RandomVerticalFlip` | xác suất 50% mỗi phép | hướng đặt lá không ảnh hưởng đến bệnh |
| `RandomRotation` | ±15°, phần trống tô trắng | lá đặt nghiêng; màu trắng khớp với nền |
| `ColorJitter` | sáng, tương phản, bão hòa ±20%; sắc độ ±0,02 | ánh sáng và máy ảnh khác nhau |

Sắc độ chỉ thay đổi rất ít vì màu là dấu hiệu quan trọng để phân biệt bệnh.

## 6. Chuẩn hóa

Cả `TRAIN_TF` và `EVAL_TF` kết thúc bằng hai bước:

1. `ToTensor`: đưa giá trị từ 0–255 về 0–1, đổi thứ tự thành (kênh, cao, rộng).
2. `Normalize`: trừ trung bình rồi chia độ lệch chuẩn của ImageNet theo từng kênh.

| | R | G | B |
|---|---|---|---|
| Trung bình | 0,485 | 0,456 | 0,406 |
| Độ lệch chuẩn | 0,229 | 0,224 | 0,225 |

Dùng số liệu ImageNet vì ba mô hình pretrained đã học với cách chuẩn hóa này.

## 7. Khi dự đoán ảnh mới

`src/predict.py` và ứng dụng web dùng lại đúng các hàm trên: `crop_leaf` → đổi cỡ 224×224 → RGB → `EVAL_TF`. Nhờ vậy ảnh mới được xử lý giống ảnh test. Trong ứng dụng web có thể tắt bước cắt nền ở thanh bên.

Ứng dụng web còn tính thêm một số chỉ số trong [`src/analysis.py`](../src/analysis.py). Các chỉ số này **không** ảnh hưởng đến dự đoán:

| Chỉ số | Cách tính |
|---|---|
| Độ nét | phương sai Laplacian của ảnh xám, cạnh dài tối đa 800 px |
| Độ sáng | trung bình kênh V |
| Viền trắng | tỷ lệ điểm trắng (S < 60, V > 120) trong dải 4% quanh mép ảnh; dưới 30% thì cảnh báo ảnh khác dữ liệu huấn luyện |
| Vùng tổn thương | tỷ lệ điểm không còn xanh (H < 22, H > 150 hoặc S < 60) trong phiến lá; chỉ tính với ảnh nền trắng |
| Ổn định khi lật | số bản trong 4 bản (gốc, lật ngang, lật dọc, lật cả hai) cho cùng dự đoán |

Trên bộ UCI, 112/120 ảnh đạt ngưỡng viền trắng; 8 ảnh còn lại không có nền trắng quanh lá. Vùng tổn thương là ước tính bằng ngưỡng màu, chưa được đối chiếu với nhãn vẽ tay.

## 8. Ảnh ngoài đồng

Để kiểm tra khả năng tổng quát hóa, `train.py --ext` nạp thêm một bộ ảnh ngoài đồng gồm 230 ảnh (89 bạc lá, 141 đốm nâu). Bộ này được xử lý khác ở hai điểm:

- Không cắt nền (`crop=False`), vì cách cắt dựa vào nền trắng.
- Bỏ ảnh đã tăng cường sẵn (tên bắt đầu bằng `aug`) và bản sao (tên chứa `Copy`).

Bộ này chỉ dùng để kiểm tra, không dùng để huấn luyện. Accuracy giảm từ 75,8–94,2% trên ảnh UCI xuống 2,2–40,0%, cho thấy mô hình chưa dùng được với ảnh chụp ngoài đồng.
