# Xử lý và tiền xử lý dữ liệu

Tài liệu này mô tả ảnh đi từ các bộ dữ liệu đến đầu vào của mô hình như thế nào. Mã nằm trong [`src/data.py`](../src/data.py) và [`src/make_splits.py`](../src/make_splits.py).

```
10.139 ảnh thuộc 6 nhãn, từ 4 nguồn
  │  scan           bỏ 2.931 ảnh aug_* của Kaggle
  │  select         bỏ ảnh trùng, bản xoay và lật
  ▼
2.516 ảnh gốc
  │  make_splits    gom ảnh gần giống thành 1.670 nhóm, chia 5 phần theo nhóm → splits.csv
  │  folds          mỗi vòng: 3 phần train, 1 phần validation, 1 phần test
  │  load_images    đưa về 224×224 RGB
  ├─ train ──────────► TRAIN_TF  tăng cường ngẫu nhiên + chuẩn hóa
  └─ val, test, app ─► EVAL_TF   chỉ chuẩn hóa
  ▼
Tensor float32 (3, 224, 224) → mô hình
```

## 1. Dữ liệu gốc

Liên kết và giấy phép của từng nguồn nằm trong [README](../README.md#dữ-liệu). Chỉ lấy các nhãn trùng với 6 nhãn của đề tài, ví dụ bỏ Tungro.

| Nguồn | Ảnh đọc được | Bạc lá | Đốm nâu | Lá khỏe | Đạo ôn | Cháy bìa lá | Khô vằn | Giữ lại |
|---|---|---|---|---|---|---|---|---|
| Kaggle (sau khi bỏ `aug_*`) | 898 | 89 | 141 | 184 | 93 | 76 | 284 | 867 |
| Sethy | 4.624 | 63 | 76 | – | 65 | – | – | 204 |
| RiceLeafBD | 1.030 | 334 | 343 | 248 | – | – | – | 925 |
| IoT-RiceMobileNet | 656 | 72 | 138 | 91 | 125 | 94 | – | 520 |
| **Tổng** | **7.208** | **558** | **698** | **523** | **283** | **170** | **284** | **2.516** |

Bộ UCI (40 ảnh bạc lá, 40 ảnh đốm nâu, nền trắng) để riêng, chỉ dùng để kiểm tra. Thứ tự trong biến `CLASSES` quyết định số thứ tự của nhãn: 0 bạc lá, 1 đốm nâu, 2 lá khỏe, 3 đạo ôn, 4 cháy bìa lá, 5 khô vằn.

**Khô vằn chỉ có trong bộ Kaggle**, nên chưa biết mô hình nhận khô vằn từ nguồn khác tốt đến đâu.

## 2. Làm sạch: `scan` và `select`

1. **Bỏ ảnh `aug_*` của Kaggle.** Đây là bản biến đổi của ảnh gốc, nhưng tên file không cho biết của ảnh nào. Nếu giữ lại, bản biến đổi của một ảnh test có thể nằm trong tập train. Việc tăng cường được làm lại lúc huấn luyện, chỉ trên tập train (mục 5).
2. **Bỏ ảnh hỏng** không giải mã được.
3. **Bỏ ảnh trùng trong bộ Kaggle** bằng mã MD5: 31 ảnh.
4. **Bỏ bản xoay, lật và ảnh gần như trùng ở ba nguồn còn lại.** MD5 không bắt được các bản này. Mỗi ảnh được đổi thành vector đặc trưng của EfficientNet-B0 (ImageNet), lấy trung bình trên 8 bản xoay và lật nên không phụ thuộc hướng ảnh. Hai ảnh có độ tương đồng cosine ≥ 0,96 được coi là một, chỉ giữ ảnh có độ phân giải cao nhất. Ảnh đã có trong Kaggle, hoặc bị các nguồn ghi nhãn khác nhau, thì bỏ.
5. **Bỏ ảnh cùng nhóm với bộ UCI**, để bộ này thật sự là ảnh mới.

Bộ Sethy giảm nhiều nhất: 4.624 ảnh chỉ còn 204, vì phần lớn là các bản xoay và lật.

Khi nạp, `load_images` đưa ảnh về 224×224 bằng `INTER_AREA` và đổi BGR sang RGB. Tỷ lệ khung hình không được giữ. Ảnh được dùng nguyên khung hình, không cắt nền, vì nền ruộng cũng màu xanh nên không tách lá đáng tin cậy bằng ngưỡng màu.

## 3. Gom nhóm ảnh gần giống: `make_splits.py`

Nhiều ảnh chụp cùng một lá, cách nhau vài giây.

![Ảnh trong cùng một nhóm](../results/groups.png)

Nếu chia ngẫu nhiên, mô hình được kiểm tra trên lá đã thấy khi huấn luyện và accuracy cao giả. Vì vậy hai ảnh được xếp vào cùng nhóm khi thỏa **một trong hai** điều kiện:

- Độ tương đồng cosine giữa hai vector đặc trưng nói trên ≥ 0,92.
- Thời điểm chụp ghi trong tên file cách nhau ≤ 10 giây.

Cả hai ngưỡng tương đồng được chọn bằng cách xem các cặp ảnh ở nhiều mức. Quan hệ có tính bắc cầu: A giống B, B giống C thì cả ba vào một nhóm. Kết quả là 1.670 nhóm, trong đó 1.441 nhóm chỉ có một ảnh; nhóm lớn nhất có 115 ảnh lá khỏe của RiceLeafBD.

**Lưu ý về nhãn:** 17 nhóm (265 ảnh) chứa ảnh mang nhãn khác nhau dù rất giống nhau hoặc chụp gần như cùng lúc, phần lớn thuộc bộ Kaggle. Có thể lá mắc nhiều bệnh, các lá khác nhau được chụp liền nhau, hoặc nhãn chưa chính xác. Nhãn được giữ nguyên như bộ gốc. Ngoài ra, ảnh bạc lá của Kaggle trông khác hẳn bạc lá của ba nguồn còn lại, và mô hình chỉ nhận đúng 20/89 ảnh này.

## 4. Chia dữ liệu: `folds`

`StratifiedGroupKFold` chia 1.670 nhóm thành 5 phần, vừa giữ mỗi nhóm trong đúng một phần, vừa giữ tỷ lệ nhãn và nguồn gần bằng nhau. Kết quả lưu trong [`src/splits.csv`](../src/splits.csv) để ai chạy lại cũng dùng đúng cách chia này.

| Phần | Bạc lá | Đốm nâu | Lá khỏe | Đạo ôn | Cháy bìa lá | Khô vằn | Tổng |
|---|---|---|---|---|---|---|---|
| 0 | 97 | 138 | 169 | 54 | 33 | 56 | 547 |
| 1 | 156 | 138 | 88 | 70 | 34 | 57 | 543 |
| 2 | 100 | 140 | 88 | 53 | 34 | 57 | 472 |
| 3 | 101 | 141 | 89 | 53 | 34 | 57 | 475 |
| 4 | 104 | 141 | 89 | 53 | 35 | 57 | 479 |

Ở vòng thứ i: phần i làm test, phần kế tiếp làm validation (chọn epoch), ba phần còn lại làm train (1.426–1.569 ảnh). Sau 5 vòng, mỗi ảnh được dự đoán đúng một lần bởi mô hình chưa từng thấy ảnh đó hay ảnh cùng nhóm.

**Lớp mất cân bằng:** đốm nâu có 698 ảnh, cháy bìa lá chỉ 170. Hàm mất mát dùng trọng số tỷ lệ nghịch với số ảnh của lớp trong tập train, và báo cáo kèm Macro F1 bên cạnh accuracy.

**Thử trên nguồn chưa từng học:** `train.py --hold-out iot` bỏ toàn bộ ảnh IoT-RiceMobileNet và ảnh cùng nhóm với chúng khỏi tập huấn luyện, rồi dùng 520 ảnh này làm test. Kết quả là 53,3%, thấp hơn nhiều so với 87,4% khi 5-fold.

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
| Viền trắng | tỷ lệ điểm trắng (S < 60, V > 120) trong dải 4% quanh mép ảnh; từ 60% trở lên thì cảnh báo, vì chỉ 18 ảnh huấn luyện vượt mức này trong khi 70/80 ảnh nền trắng của UCI vượt |
| Ổn định khi lật | số bản trong 4 bản (gốc, lật ngang, lật dọc, lật cả hai) cho cùng dự đoán |

### Phân vùng tổn thương: `segment`

1. **Xác định phiến lá.** Người dùng khoanh quanh lá trên ảnh. Nếu không khoanh: ảnh nền trắng được tách bằng độ bão hòa màu; ảnh ngoài ruộng chỉ được gợi ý vùng đổi màu gần tâm bằng GrabCut và **không** tính tỷ lệ, vì cách tự động này hay dính nền.
2. **Phân loại từng điểm ảnh** theo kênh a* của không gian màu LAB (xanh lục ↔ đỏ): hoại tử khi a* > 136, hoặc nhạt màu (S < 65) và a* > 118; úa vàng khi a* > 121; còn lại là xanh. Thanh "Độ nhạy" dịch các ngưỡng này.
3. **Tính tỷ lệ** hoại tử và úa vàng trên diện tích lá.

Đây là ước tính bằng ngưỡng màu, chưa được đối chiếu với nhãn vẽ tay. Bộ dữ liệu không có nhãn phân vùng nên không huấn luyện được mô hình phân đoạn.
