# 100 câu hỏi đáp về bệnh lá lúa

Trang **Hỏi đáp** của ứng dụng đọc trực tiếp file này. Mỗi dòng `##` là một chủ đề, mỗi dòng `###` là một câu hỏi, phần bên dưới là câu trả lời. Sửa hoặc thêm câu hỏi ở đây rồi khởi động lại ứng dụng.

Số liệu về mô hình lấy từ [`results/metrics.json`](../results/metrics.json); nếu huấn luyện lại thì cần cập nhật các câu có số liệu.

## Kiến thức chung

### Ứng dụng nhận dạng được những bệnh nào?
Ứng dụng phân biệt 6 nhãn:

- **Bạc lá** (Bacterial Leaf Blight), do vi khuẩn
- **Đốm nâu** (Brown Spot), do nấm
- **Đạo ôn** (Leaf Blast), do nấm
- **Cháy bìa lá** (Leaf Scald), do nấm
- **Khô vằn** (Sheath Blight), do nấm
- **Lá khỏe** (Healthy Rice Leaf)

Bệnh khác không nằm trong danh sách này nên ứng dụng không nhận ra được.

### Bệnh nào do nấm, bệnh nào do vi khuẩn?
Trong các nhãn của ứng dụng, chỉ **bạc lá** do vi khuẩn gây ra. **Đốm nâu, đạo ôn, cháy bìa lá và khô vằn** đều do nấm.

Phân biệt điều này rất quan trọng, vì thuốc trị nấm không trị được bệnh do vi khuẩn và ngược lại.

### Vì sao lá lúa bị bệnh thì năng suất giảm?
Lá là nơi cây quang hợp để tạo chất nuôi hạt. Khi lá bị cháy hoặc đầy vết bệnh, diện tích lá xanh giảm nên hạt lép và nhẹ hơn.

Ba lá trên cùng, nhất là **lá đòng**, đóng góp nhiều nhất cho việc nuôi hạt. Vì vậy bệnh lan đến lá đòng vào lúc trỗ thường gây thiệt hại lớn hơn bệnh chỉ ở các lá già phía dưới.

### Giai đoạn nào của cây lúa dễ bị bệnh nhất?
Tùy bệnh:

- **Đạo ôn:** có thể gặp từ giai đoạn mạ đến trỗ; đáng lo nhất là lúc đẻ nhánh (đạo ôn lá) và lúc trỗ (đạo ôn cổ bông).
- **Bạc lá:** thường rõ nhất từ cuối đẻ nhánh đến trỗ, sau các đợt mưa gió.
- **Khô vằn:** từ cuối đẻ nhánh trở đi, khi ruộng đã khép tán.
- **Đốm nâu và cháy bìa lá:** hay thấy ở giai đoạn sau, trên lá trưởng thành.

### Bệnh trên lá lúa lây lan bằng cách nào?
- **Gió và nước mưa bắn** mang bào tử nấm hoặc vi khuẩn sang lá khác.
- **Nước ruộng** mang hạch nấm khô vằn và vi khuẩn bạc lá đi xa hơn.
- **Lá chạm nhau** trong ruộng rậm rạp, nhất là với khô vằn.
- **Hạt giống nhiễm bệnh**, đáng chú ý với đốm nâu, đạo ôn và cháy bìa lá.
- **Rơm rạ, lúa chét và cỏ dại** giữ mầm bệnh từ vụ trước.

### Một lá lúa có thể mắc nhiều bệnh cùng lúc không?
Có. Trên cùng một ruộng, thậm chí cùng một lá, có thể gặp nhiều bệnh.

Ứng dụng chỉ chọn **một nhãn cho mỗi ảnh**, nên khi lá có nhiều bệnh, hãy xem cả nhãn đứng thứ hai trong bảng xác suất. Nếu ảnh chứa nhiều lá mang bệnh khác nhau, bạn có thể khoanh một lá rồi bật **Chỉ dự đoán vùng đã khoanh**.

### Lá lúa bị vàng có chắc là bị bệnh không?
Không chắc. Lá vàng còn có thể do:

- Thiếu dinh dưỡng, ví dụ thiếu đạm làm các lá già vàng trước.
- Ngộ độc phèn, ngộ độc hữu cơ, ngập úng hoặc khô hạn.
- Rầy, bọ trĩ và các sâu hại khác.
- Lá già tự nhiên vào cuối vụ.

Nếu lá vàng đều, không có đốm hay vết bệnh rõ ràng, hãy kiểm tra rễ, nước và phân bón trước khi nghĩ đến nấm hoặc vi khuẩn.

### Bệnh trên lá lúa có lây sang người không?
Các mầm bệnh gây hại lá lúa trong ứng dụng này là bệnh của cây, không được biết là gây bệnh cho người khỏe mạnh qua tiếp xúc thông thường ngoài đồng.

Tuy vậy, không nên ăn gạo đã **mốc** hoặc có mùi lạ, và cần tuân thủ thời gian cách ly nếu ruộng đã phun thuốc.

### Tungro, vàng lùn, lùn xoắn lá có nằm trong ứng dụng không?
Không. Đây là các bệnh do virus, lây qua rầy, và không có trong 6 nhãn. Nếu bạn đưa ảnh các bệnh này vào, ứng dụng vẫn xếp vào một trong 6 nhãn và **kết quả sẽ sai**.

Khi cây lùn, lá vàng cam hoặc xoắn và ruộng có nhiều rầy, hãy báo cán bộ bảo vệ thực vật địa phương sớm vì bệnh virus không có thuốc chữa cho cây đã nhiễm.

### Bệnh trên lá đã khô có hồi phục được không?
Không. Phần lá đã chết không xanh trở lại, kể cả khi bệnh đã được chặn.

Dấu hiệu cho thấy bệnh đã dừng là **vết bệnh không lớn thêm** và **lá mới ra không có vết**. Vì vậy hãy theo dõi lá non trong những ngày tiếp theo thay vì chờ vết cũ biến mất.

## Bạc lá

### Bệnh bạc lá do đâu gây ra?
Do vi khuẩn *Xanthomonas oryzae* pv. *oryzae*. Vi khuẩn xâm nhập qua lỗ thoát nước ở mép lá và qua vết xây xát, rồi phát triển trong mạch dẫn của lá. Vì thế vết bệnh thường bắt đầu từ mép hoặc chóp lá và kéo dài theo gân.

### Nhận biết bệnh bạc lá như thế nào?
- Vết bệnh là **sọc dài** chạy từ chóp hoặc mép lá xuống.
- Màu chuyển từ xanh tái sang vàng, rồi trắng xám khi khô.
- Ranh giới giữa phần bệnh và phần xanh thường **gợn sóng**.
- Sáng sớm, trên vết bệnh mới có thể thấy giọt dịch đục như sữa, khi khô thành hạt nhỏ màu vàng.

### Điều kiện nào làm bệnh bạc lá phát triển mạnh?
Thời tiết nóng ẩm (khoảng 25–34°C, độ ẩm trên 70%), nhất là sau **mưa giông, gió mạnh** làm lá xây xát. Ruộng ngập sâu và **bón thừa đạm** cũng làm bệnh nặng hơn.

### Cách thử nhanh xem có phải bạc lá không?
Thử dịch vi khuẩn trong nước:

1. Cắt một đoạn lá ở ranh giới giữa phần bệnh và phần còn xanh.
2. Đặt đầu cắt vào cốc thủy tinh chứa nước trong.
3. Soi ra ánh sáng, chờ vài phút.

Nếu có **dòng dịch đục chảy ra từ đầu cắt**, khả năng cao là bạc lá. Các bệnh do nấm không cho hiện tượng này. Đây chỉ là phép thử nhanh; muốn chắc chắn cần gửi mẫu cho cơ quan bảo vệ thực vật.

### Bệnh bạc lá làm giảm năng suất bao nhiêu?
Tùy giống, thời điểm nhiễm và mức độ. Các tài liệu thường nêu mức giảm khoảng **10–50%**; trường hợp nhiễm sớm, nặng trên giống mẫn cảm có thể trên 70%. Nếu bệnh chỉ xuất hiện muộn, gần thu hoạch, thiệt hại thường nhỏ hơn nhiều.

### Phòng bệnh bạc lá bằng cách nào?
- Dùng **giống kháng** phù hợp với địa phương, đây là biện pháp hiệu quả nhất.
- Bón đạm cân đối, chia nhiều lần, không bón muộn quá mức.
- Tiêu nước hợp lý, tránh để ruộng ngập sâu.
- Dọn cỏ dại, lúa chét và tàn dư vụ trước.
- Hạn chế làm lá bị xây xát, nhất là khi lá còn ướt.

### Ruộng đang bị bạc lá thì nên làm gì ngay?
1. **Ngừng bón đạm** và không phun phân bón lá, chất kích thích sinh trưởng.
2. Không để ruộng ngập sâu; hạn chế cho nước chảy từ ruộng bệnh sang ruộng khác.
3. Tránh đi lại trong ruộng khi lá còn ướt.
4. Theo dõi hằng ngày xem bệnh có lan lên lá đòng không.
5. Gửi ảnh hoặc mẫu lá cho cán bộ bảo vệ thực vật địa phương để được hướng dẫn tiếp.

### Thuốc trừ nấm có trị được bệnh bạc lá không?
Không. Bạc lá do **vi khuẩn** nên thuốc chỉ trừ nấm không có tác dụng, vừa tốn tiền vừa làm chậm việc xử lý đúng.

Bệnh vi khuẩn khó trị khi đã lan rộng, vì vậy giống kháng và bón đạm cân đối quan trọng hơn phun thuốc. Hãy hỏi cán bộ bảo vệ thực vật trước khi mua thuốc.

### Vì sao sau mưa bão ruộng hay bùng phát bạc lá?
Gió mạnh làm lá cọ vào nhau và rách, tạo vết thương cho vi khuẩn xâm nhập. Mưa bắn và nước chảy tràn mang vi khuẩn từ lá bệnh sang lá khỏe.

Sau mỗi đợt mưa giông, nên thăm ruộng trong vài ngày, xem kỹ mép và chóp lá, và **không bón đạm ngay** nếu đã thấy vết bệnh.

## Đạo ôn

### Bệnh đạo ôn do đâu gây ra?
Do nấm *Pyricularia oryzae*, còn gọi là *Magnaporthe oryzae*. Nấm tạo rất nhiều bào tử trên vết bệnh, bay theo gió sang lá khác và xâm nhập khi mặt lá ướt. Nông dân nhiều nơi còn gọi đây là bệnh **cháy lá**.

### Nhận biết vết đạo ôn trên lá như thế nào?
- Ban đầu là chấm nhỏ màu xanh xám hoặc nâu.
- Khi phát triển, vết có **hình thoi**, hai đầu nhọn dọc theo lá.
- Tâm vết **xám trắng**, viền nâu.
- Bệnh nặng thì các vết nối liền làm cháy cả lá.

Hình thoi là dấu hiệu dễ nhớ nhất để phân biệt với đốm nâu.

### Thời tiết nào làm đạo ôn bùng phát?
Trời **mát, ẩm, nhiều sương**, đêm lạnh ngày ấm, mưa phùn hoặc âm u kéo dài. Mấu chốt là mặt lá bị ướt nhiều giờ.

Ở miền Bắc và đồng bằng sông Cửu Long, vụ đông xuân thường có kiểu thời tiết này nên cần thăm ruộng thường xuyên hơn.

### Đạo ôn lá và đạo ôn cổ bông khác nhau thế nào?
Cùng một loại nấm nhưng khác vị trí:

- **Đạo ôn lá** gây vết hình thoi trên lá, làm giảm diện tích lá xanh.
- **Đạo ôn cổ bông** làm cổ bông thâm nâu đen, chặn dinh dưỡng lên hạt, bông bị lép hoặc gãy gục.

Đạo ôn cổ bông thường gây mất năng suất trực tiếp hơn. Ứng dụng chỉ học ảnh **lá**, không nhận dạng được đạo ôn cổ bông.

### Đạo ôn trên lá có dẫn đến đạo ôn cổ bông không?
Có thể. Vết bệnh trên lá là nguồn bào tử, nên ruộng nhiễm đạo ôn lá mà gặp trời ẩm lúc trỗ sẽ có nguy cơ cao bị đạo ôn cổ bông.

Tuy nhiên cổ bông vẫn có thể nhiễm dù trước đó lá ít bệnh, vì bào tử bay từ ruộng khác tới. Nên thăm ruộng kỹ từ trước khi trỗ và làm theo thông báo của cơ quan bảo vệ thực vật địa phương.

### Vì sao bón nhiều đạm lại dễ bị đạo ôn?
Thừa đạm làm lá mềm, mỏng, xanh đậm và ruộng rậm rạp, giữ ẩm lâu. Nấm xâm nhập lá mềm dễ hơn và lây nhanh hơn trong tán dày.

Nên bón đạm **chia nhiều lần**, dựa vào màu lá (có thể dùng bảng so màu lá lúa), và không bón đạm khi bệnh đang phát triển.

### Phòng bệnh đạo ôn bằng cách nào?
- Chọn giống ít nhiễm và thay đổi giống khi giống cũ bắt đầu mất tính kháng.
- Gieo sạ vừa phải để ruộng thông thoáng.
- Bón đạm cân đối với lân, kali.
- **Giữ đủ nước ruộng**, vì ruộng khô hạn làm bệnh nặng hơn.
- Dùng hạt giống sạch, dọn rơm rạ bệnh.
- Thăm đồng thường xuyên khi trời mát, ẩm, nhiều sương.

### Ruộng đang bị đạo ôn thì nên làm gì ngay?
1. **Ngừng bón đạm**, phân bón lá và chất kích thích sinh trưởng.
2. **Giữ đủ nước** trong ruộng, không để khô.
3. Kiểm tra nhiều điểm trong ruộng để biết bệnh đang ở mức nào.
4. Báo cán bộ bảo vệ thực vật địa phương sớm, nhất là khi lúa sắp trỗ, vì thời điểm xử lý rất quan trọng.
5. Chỉ bón phân lại khi bệnh đã dừng và lá mới ra sạch vết.

### Vì sao giống kháng đạo ôn sau vài vụ lại bị bệnh?
Nấm đạo ôn có nhiều chủng và biến đổi nhanh. Khi một giống được trồng liên tục trên diện rộng, các chủng gây hại được giống đó sẽ chiếm ưu thế, làm tính kháng giảm dần.

Vì vậy nên luân đổi giống, không trồng một giống duy nhất trên cả vùng, và vẫn thăm đồng dù đang trồng giống được giới thiệu là kháng.

### Vì sao ứng dụng hay nhầm bệnh đạo ôn?
Đạo ôn là nhãn khó nhất của ứng dụng. Trong 5-fold cross-validation, mô hình gộp chỉ phát hiện đúng **68,9%** ảnh đạo ôn; trên nguồn ảnh chưa từng học chỉ đúng **17/125** ảnh.

Vết đạo ôn khi còn nhỏ giống đốm nâu, còn khi nặng làm cháy lá thì giống bạc lá. Nếu nghi đạo ôn, hãy soi hình dạng vết bằng mắt và hỏi cán bộ kỹ thuật, đừng chỉ dựa vào ứng dụng.

## Đốm nâu

### Bệnh đốm nâu do đâu gây ra?
Do nấm *Bipolaris oryzae*. Bệnh thường gặp trên ruộng **đất nghèo dinh dưỡng**, thiếu nước hoặc cây sinh trưởng kém, nên hay được xem là dấu hiệu cây đang thiếu ăn.

### Nhận biết bệnh đốm nâu như thế nào?
- Đốm **tròn hoặc bầu dục**, màu nâu, rải rác khắp mặt lá.
- Đốm lớn có thể có tâm xám và thường có **quầng vàng** xung quanh.
- Trên hạt có thể thấy vết nâu hoặc đen, làm hạt lem.

### Bệnh đốm nâu có liên quan gì đến đất và phân bón?
Liên quan nhiều. Bệnh hay nặng trên đất nghèo, thiếu **kali hoặc silic**, đất phèn hoặc ruộng bị khô hạn, vì cây yếu nên dễ nhiễm.

Do đó cải thiện đất và bón phân cân đối thường là cách xử lý gốc rễ, còn phun thuốc mà không sửa dinh dưỡng thì bệnh dễ quay lại.

### Đốm nâu có lây qua hạt giống không?
Có. Nấm có thể sống trong hạt giống tới khoảng **4 năm** và lây sang cây con, đồng thời đi theo hạt đến vùng khác.

Vì vậy không nên lấy hạt từ ruộng bị đốm nâu nặng để làm giống.

### Xử lý hạt giống để phòng đốm nâu như thế nào?
Cách không dùng hóa chất là ngâm **nước nóng khoảng 53–54°C trong 10–12 phút** trước khi ngâm ủ bình thường. Nông dân thường pha theo tỷ lệ "3 sôi 2 lạnh" để được mức nhiệt gần như vậy.

Nên đo bằng nhiệt kế, vì nóng quá làm chết mầm, nguội quá không diệt được nấm. Hãy thử với một ít hạt trước.

### Phòng bệnh đốm nâu bằng cách nào?
- Dùng hạt giống sạch hoặc đã xử lý.
- Bón phân cân đối, chú ý **kali**; đất thiếu silic thì bổ sung silic.
- Giữ đủ nước, tránh để ruộng khô hạn.
- Cải tạo đất nghèo bằng phân hữu cơ hoai mục.
- Dọn tàn dư và cỏ dại sau vụ.

### Bệnh đốm nâu có nguy hiểm không?
Vài đốm trên lá già thường không đáng lo. Bệnh đáng chú ý khi:

- Đốm dày trên các lá phía trên, nhất là lá đòng.
- Cây mạ bị nhiễm, còi cọc hoặc chết.
- Hạt bị lem, giảm chất lượng gạo và không dùng làm giống được.

Khi đó, ngoài xử lý bệnh, cần xem lại dinh dưỡng và nước của ruộng.

### Ứng dụng nhận dạng đốm nâu tốt đến mức nào?
Khá tốt. Trong 5-fold cross-validation, mô hình gộp phát hiện đúng **90,3%** ảnh đốm nâu. Trên nguồn chưa từng học đúng 118/138 ảnh, và trên bộ UCI nền trắng đúng 38/40 ảnh.

Tuy vậy, với ảnh từ nguồn lạ, ứng dụng hay gán nhầm **đạo ôn** thành đốm nâu (78/125 ảnh). Khi thấy kết quả đốm nâu, vẫn nên xem vết có hình thoi hay không.

## Khô vằn

### Bệnh khô vằn do đâu gây ra?
Do nấm *Rhizoctonia solani*. Nấm tạo các **hạch nấm** nhỏ, sống lâu trong đất và nổi trên mặt nước khi làm đất, rồi bám vào bẹ lá để gây bệnh. Nhiều nơi ở miền Nam gọi bệnh này là **đốm vằn**.

### Nhận biết bệnh khô vằn như thế nào?
- Vết bệnh lớn, **loang lổ như vằn da hổ**.
- Tâm xám trắng, viền nâu.
- Thường bắt đầu ở **bẹ lá sát mặt nước**, sau đó lan lên phiến lá.
- Có thể thấy hạch nấm nhỏ màu trắng rồi chuyển nâu trên vết bệnh.

Hãy vạch gốc lúa ra xem, vì nhìn từ trên xuống dễ bỏ sót.

### Điều kiện nào làm bệnh khô vằn nặng?
Trời **nóng ẩm**, ruộng rậm rạp thiếu thông thoáng, bón thừa đạm, và hạch nấm còn nhiều từ vụ trước. Ruộng gieo sạ quá dày là nơi bệnh lan nhanh nhất, vì các bẹ lá chạm nhau và luôn ẩm.

### Làm sao phòng bệnh khô vằn?
- **Gieo sạ thưa hợp lý** để ruộng thông thoáng.
- Bón đạm cân đối, chia nhiều lần.
- Khi bừa ruộng, **vớt hạch nấm và rác nổi** dồn ở góc ruộng, mang đi tiêu hủy.
- Dọn cỏ bờ, vì nhiều loại cỏ cũng mang nấm này.
- Thăm ruộng từ cuối đẻ nhánh và kiểm tra bẹ lá sát gốc.

### Hạch nấm là gì và vì sao phải vớt bỏ?
Hạch nấm là khối sợi nấm kết chặt lại, nhỏ, màu nâu, giúp nấm sống qua thời gian không có lúa. Khi cho nước vào làm đất, hạch **nổi lên và dạt vào góc ruộng**.

Vớt bỏ lúc này là cách rẻ và không dùng hóa chất để giảm nguồn bệnh cho vụ mới.

### Ruộng đang bị khô vằn thì nên làm gì?
1. **Ngừng bón đạm** cho đến khi bệnh dừng.
2. Không để nước ngập sâu kéo dài; điều chỉnh mực nước để gốc lúa thoáng hơn.
3. Vạch gốc kiểm tra nhiều điểm, ghi lại bệnh đã lên đến lá thứ mấy.
4. Hỏi cán bộ bảo vệ thực vật nếu bệnh đang leo lên các lá trên hoặc lúa sắp trỗ.

### Có giống lúa kháng khô vằn không?
Hiện chưa có giống nào kháng hoàn toàn; các giống chỉ khác nhau ở mức nhiễm nặng hay nhẹ. Giống thấp cây, đẻ nhiều nhánh và tán dày thường dễ bị nặng hơn.

Vì vậy với khô vằn, **mật độ gieo sạ, lượng đạm và vệ sinh đồng ruộng** quan trọng hơn việc chọn giống.

### Khô vằn có lây từ cây khác sang lúa không?
Có. Nấm *Rhizoctonia solani* gây hại nhiều loại cây, trong đó có ngô, đậu tương và nhiều loài cỏ. Cỏ bờ và tàn dư cây trồng luân canh có thể là nguồn bệnh.

Nên dọn sạch cỏ bờ và tàn dư trước khi xuống giống.

### Ứng dụng nhận dạng khô vằn tốt đến mức nào?
Trong 5-fold cross-validation, mô hình gộp phát hiện đúng **93,0%** ảnh khô vằn.

Tuy nhiên, toàn bộ ảnh khô vằn đều đến từ **một nguồn duy nhất** (Kaggle), nên chưa biết ứng dụng nhận đúng đến đâu với ảnh từ nơi khác. Con số này có thể cao hơn thực tế khi bạn tự chụp.

## Cháy bìa lá

### Bệnh cháy bìa lá trong ứng dụng là bệnh gì?
Là bệnh **Leaf Scald**, do nấm *Microdochium oryzae* (*Monographella albescens*) gây ra. Vết cháy lan từ chóp hoặc mép lá, có các vân đậm nhạt xen kẽ.

Lưu ý: nhiều địa phương dùng tên "cháy bìa lá" để gọi bệnh **bạc lá**. Trong ứng dụng, đây là hai nhãn khác nhau.

### Ở chỗ tôi gọi bạc lá là cháy bìa lá, vậy đọc kết quả thế nào?
Hãy nhìn **tên tiếng Anh** ghi kèm nhãn:

- **Bacterial Leaf Blight** là bệnh do vi khuẩn, nơi bạn gọi là cháy bìa lá; ứng dụng ghi là **Bạc lá**.
- **Leaf Scald** là bệnh do nấm; ứng dụng ghi là **Cháy bìa lá**.

Khi trao đổi với cán bộ kỹ thuật hoặc đại lý thuốc, nên nói rõ do vi khuẩn hay do nấm để tránh nhầm, vì cách xử lý khác nhau.

### Nhận biết bệnh cháy bìa lá như thế nào?
- Vết bệnh bắt đầu từ **chóp hoặc mép lá**.
- Có các **dải nâu đậm và nhạt xen kẽ**, xếp như gợn sóng.
- Vết mới có màu xanh xám, trông như ngấm nước; vết cũ khô và bạc màu như bị bỏng.

Các dải vân xen kẽ là dấu hiệu đặc trưng nhất.

### Điều kiện nào làm bệnh cháy bìa lá phát triển?
Thời tiết **mưa nhiều, ấm** (trên khoảng 24°C), ruộng bón nhiều đạm và lá bị xây xát. Hạt giống nhiễm bệnh được xem là nguồn bệnh chính.

### Phòng bệnh cháy bìa lá bằng cách nào?
- Dùng **hạt giống sạch**, không lấy giống từ ruộng bệnh.
- Bón đạm vừa đủ và **chia nhiều lần**.
- Dọn tàn dư lá bệnh sau thu hoạch.
- Không gieo sạ quá dày.

### Vì sao ứng dụng hay nhầm bệnh cháy bìa lá?
Vì nhãn này có ít ảnh nhất: chỉ **170** trong 2.516 ảnh. Mô hình gộp phát hiện đúng **75,3%** trong 5-fold cross-validation, nhưng trên nguồn chưa từng học chỉ đúng **13/94** ảnh.

Lỗi hay gặp là nhầm thành **bạc lá**, vì cả hai cùng cháy từ mép hoặc chóp lá. Hãy nhìn các dải vân xen kẽ hoặc thử dịch vi khuẩn để phân biệt.

## Phân biệt bệnh

### Phân biệt đạo ôn và đốm nâu thế nào?
| | Đạo ôn | Đốm nâu |
|---|---|---|
| Hình dạng | Hình thoi, hai đầu nhọn | Tròn hoặc bầu dục |
| Tâm vết | Xám trắng, rộng | Nâu, đốm lớn mới có tâm xám |
| Khi nặng | Các vết nối liền, cháy lá | Nhiều đốm rải rác |
| Ruộng thường gặp | Thừa đạm, trời mát ẩm | Đất nghèo, thiếu kali, khô hạn |

Vết đạo ôn mới còn nhỏ rất giống đốm nâu, nên hãy xem lại sau 2–3 ngày.

### Phân biệt bạc lá và cháy bìa lá thế nào?
Cả hai đều cháy từ mép hoặc chóp lá.

- **Bạc lá:** sọc dài màu vàng đến trắng xám, mép vết gợn sóng, **không có vân**; do vi khuẩn.
- **Cháy bìa lá:** có **các dải nâu đậm nhạt xen kẽ**; do nấm.

Nếu vẫn không chắc, cắt lá và đặt vào nước trong: có dịch đục chảy ra thì nghiêng về bạc lá.

### Phân biệt đạo ôn và khô vằn thế nào?
- **Vị trí:** khô vằn bắt đầu ở bẹ lá sát mặt nước rồi lan lên; đạo ôn thường có vết ngay trên phiến lá.
- **Hình dạng:** khô vằn là mảng lớn loang lổ như vằn da hổ; đạo ôn là vết hình thoi riêng lẻ.
- **Thời tiết:** khô vằn thích nóng ẩm; đạo ôn thích mát, ẩm, nhiều sương.

### Phân biệt bạc lá với cháy lá do đạo ôn thế nào?
Khi đạo ôn nặng, các vết nối lại làm lá cháy và dễ nhầm với bạc lá. Hãy tìm:

- **Vết hình thoi** còn sót ở phần lá xanh hoặc trên lá bên cạnh: nghiêng về đạo ôn.
- **Vệt dài liền mạch** từ mép hoặc chóp lá, không có đốm riêng: nghiêng về bạc lá.

Đây cũng là chỗ ứng dụng hay nhầm, nên cần xem nhiều lá thay vì một lá.

### Phân biệt đốm nâu với lá thiếu kali thế nào?
Lá thiếu kali thường **vàng hoặc nâu từ chóp và mép lá già vào trong**, có thể kèm đốm nâu nhỏ. Đốm nâu do nấm là các đốm tròn rõ, có quầng vàng, rải khắp mặt lá.

Hai hiện tượng hay đi cùng nhau, vì cây thiếu kali dễ nhiễm đốm nâu. Nếu cả ruộng cùng bị, nên xem lại phân bón trước.

### Phân biệt bông bạc do đạo ôn cổ bông và do sâu đục thân thế nào?
- **Sâu đục thân:** bông trắng, **rút nhẹ là tuột ra**, thân có lỗ đục hoặc phân sâu.
- **Đạo ôn cổ bông:** cổ bông **thâm nâu đen**, bông gãy gục tại đó, rút không tuột dễ dàng.

Ứng dụng chỉ nhận dạng bệnh trên lá nên không trả lời được trường hợp này từ ảnh.

### Vết trắng trên lá do sâu cuốn lá khác bệnh bạc lá thế nào?
Sâu cuốn lá ăn phần xanh, để lại **vệt trắng trong, chạy dọc gân**, lá thường bị **cuốn thành ống** và có sâu hoặc phân sâu bên trong.

Bạc lá không làm lá cuốn thành ống theo cách đó; vết lan từ mép hoặc chóp, chuyển vàng rồi trắng xám. Ứng dụng chưa học ảnh sâu hại nên có thể gán nhầm.

### Khi nào cần gửi mẫu lá đi kiểm tra?
Nên gửi mẫu hoặc mời cán bộ đến xem khi:

- Ứng dụng báo **Chưa kết luận được** hoặc kết quả trái với những gì bạn thấy.
- Bệnh lan nhanh trong vài ngày.
- Lúa sắp trỗ hoặc đang trỗ.
- Cây có triệu chứng lạ như lùn, xoắn lá, vàng cam.
- Bạn đang định phun thuốc trên diện tích lớn.

Nên lấy vài lá có cả phần bệnh và phần xanh, để trong túi giấy, ghi giống lúa, tuổi lúa và phân đã bón.

## Phòng bệnh và chăm sóc ruộng

### Tôi nên dùng thuốc gì để trị bệnh?
Ứng dụng **không khuyến cáo tên thuốc hay liều lượng**, vì kết quả nhận dạng có thể sai, còn thuốc được phép dùng thay đổi theo thời gian và địa phương.

Trước khi phun, hãy:

1. Xác nhận bệnh với cán bộ bảo vệ thực vật hoặc khuyến nông.
2. Hỏi rõ thuốc trong danh mục được phép sử dụng.
3. Đọc nhãn và tuân thủ thời gian cách ly.

Trong lúc chờ, bạn có thể ngừng bón đạm và điều chỉnh nước ngay.

### Nguyên tắc "4 đúng" khi dùng thuốc là gì?
- **Đúng thuốc:** đúng loại cho đúng bệnh, còn hạn, trong danh mục được phép.
- **Đúng lúc:** đúng thời điểm bệnh cần xử lý, tránh lúc mưa, gió to, nắng gắt.
- **Đúng liều lượng và nồng độ:** theo nhãn, không tự tăng.
- **Đúng cách:** phun đúng vị trí bệnh, không tự ý pha trộn nhiều loại.

Luôn mang đồ bảo hộ và thu gom vỏ bao bì đúng nơi quy định.

### Bón phân thế nào để lúa ít bệnh?
- **Không bón thừa đạm**, vì phần lớn bệnh trong ứng dụng đều nặng hơn khi thừa đạm.
- Chia đạm làm nhiều lần theo giai đoạn sinh trưởng.
- Cân đối với lân và **kali**; đất nghèo nên thêm phân hữu cơ hoai mục.
- Dùng **bảng so màu lá lúa** để biết khi nào cây thật sự cần đạm.
- Tạm dừng bón đạm khi bệnh đang phát triển.

Lượng cụ thể tùy đất, giống và mùa vụ, nên hỏi khuyến nông địa phương.

### Gieo sạ dày hay thưa thì ít bệnh hơn?
**Thưa hợp lý** thì ít bệnh hơn. Ruộng quá dày bị ẩm, thiếu sáng và lá chạm nhau, thuận lợi cho khô vằn và đạo ôn.

Mô hình canh tác tiên tiến ở Cần Thơ dùng sạ hàng với **80–100 kg giống/ha** và ghi nhận đạo ôn ít hơn ruộng đối chứng của nông dân. Lượng phù hợp với ruộng của bạn nên hỏi khuyến nông địa phương.

### Quản lý nước ruộng thế nào khi có bệnh?
Tùy bệnh:

- **Đạo ôn, đốm nâu:** giữ đủ nước, tránh để ruộng khô hạn.
- **Bạc lá:** không để ngập sâu, tránh cho nước chảy từ ruộng bệnh sang ruộng khác.
- **Khô vằn:** tránh ngập sâu kéo dài để gốc lúa thoáng hơn.

Vì hướng xử lý khác nhau, nên xác định đúng bệnh trước khi rút hoặc thêm nước.

### "1 phải 5 giảm" và "3 giảm 3 tăng" là gì?
**3 giảm 3 tăng:** giảm lượng giống, phân đạm, thuốc bảo vệ thực vật; tăng năng suất, chất lượng, hiệu quả kinh tế.

**1 phải 5 giảm:** phải dùng giống xác nhận; giảm lượng giống, phân đạm, thuốc bảo vệ thực vật, nước tưới và thất thoát sau thu hoạch.

Cả hai đều giúp giảm bệnh, vì gieo thưa hơn và bón ít đạm hơn làm ruộng thông thoáng.

### Xử lý rơm rạ sau vụ bị bệnh thế nào?
Rơm rạ và gốc rạ có thể giữ mầm bệnh sang vụ sau. Có thể:

- Thu gom rơm ra khỏi ruộng, ủ hoai bằng chế phẩm vi sinh.
- Cày vùi sớm và để đủ thời gian phân hủy trước khi xuống giống, tránh ngộ độc hữu cơ.
- Dọn lúa chét và cỏ bờ.

Hạn chế đốt đồng vì gây ô nhiễm không khí và làm mất chất hữu cơ của đất.

### Chọn giống lúa thế nào để ít bệnh?
- Dùng **giống xác nhận**, nguồn gốc rõ ràng, hạt sạch bệnh.
- Hỏi khuyến nông giống nào ít nhiễm **đạo ôn và bạc lá** tại địa phương, vì chủng bệnh mỗi vùng mỗi khác.
- Không trồng một giống liên tục nhiều vụ trên diện rộng.

Nhiều giống chất lượng cao hiện nay ít kháng hoặc chỉ kháng tạm thời, nên trồng chúng thì phải thăm đồng kỹ hơn.

### Bao lâu nên thăm ruộng một lần?
Thông thường khoảng **mỗi tuần một lần**; tăng lên 2–3 ngày một lần khi thời tiết thuận lợi cho bệnh, sau mưa bão hoặc khi lúa sắp trỗ.

Mỗi lần nên xem ít nhất 5 điểm theo hai đường chéo, vạch gốc kiểm tra bẹ lá, và chụp ảnh ghi ngày để so sánh bệnh có lan thêm không.

### Có nên phun thuốc phòng khi chưa thấy bệnh không?
Không nên phun định kỳ khi không có nguy cơ, vì tốn kém, hại thiên địch và dễ làm nấm kháng thuốc.

Có một ngoại lệ thường được khuyến cáo là **đạo ôn cổ bông**: khi thấy triệu chứng thì đã muộn, nên ở vùng và giống có nguy cơ cao, cơ quan bảo vệ thực vật có thể khuyên phun phòng quanh lúc trỗ. Hãy làm theo thông báo của địa phương.

### Luân canh có giúp giảm bệnh lúa không?
Có. Trồng cây khác hoặc để đất nghỉ giữa hai vụ lúa làm đứt nguồn thức ăn của mầm bệnh chuyên hại lúa, đồng thời cải thiện đất.

Với **khô vằn**, hiệu quả còn tùy cây luân canh, vì nấm này hại cả ngô và đậu tương. Nên hỏi khuyến nông để chọn cây phù hợp.

### Hỏi cán bộ bảo vệ thực vật ở đâu?
Bạn có thể liên hệ:

- Cán bộ nông nghiệp hoặc khuyến nông của **xã, phường**.
- Cơ quan trồng trọt và bảo vệ thực vật của **tỉnh, thành phố**.
- Hợp tác xã nông nghiệp tại địa phương.

Khi hỏi, nên có sẵn ảnh chụp gần vết bệnh, ảnh toàn ruộng, tên giống, tuổi lúa, phân và thuốc đã dùng.

## Cách dùng ứng dụng

### Cách dùng ứng dụng để nhận dạng bệnh?
1. Mở trang **Dự đoán**.
2. Tải ảnh lên, dán bằng **Ctrl+V**, chụp trực tiếp hoặc chọn **Ảnh mẫu**.
3. Đọc nhãn, xác suất và cảnh báo ở cột giữa.
4. Xem các tab bên phải: phân vùng tổn thương, Grad-CAM, so sánh mô hình, chất lượng ảnh và thông tin bệnh.
5. Bấm **Tải báo cáo (CSV)** nếu muốn lưu kết quả.

### Chụp ảnh thế nào để dự đoán tốt?
- **Một lá** chiếm phần lớn khung hình.
- Đủ nét, lấy nét vào vết bệnh; tránh rung tay.
- Đủ sáng, tránh nắng gắt và bóng đổ.
- Chụp **ngoài ruộng**, không đặt lá trên giấy trắng.
- Cạnh ngắn của ảnh từ 224 px trở lên.

Nên chụp vài lá khác nhau rồi so sánh kết quả, thay vì tin vào một ảnh.

### Vì sao không nên chụp lá trên nền trắng?
Vì mô hình học từ ảnh chụp ngoài ruộng, chỉ 18 trong 2.516 ảnh huấn luyện có nền trắng. Trên 80 ảnh nền trắng của bộ UCI, mô hình gộp chỉ đúng **40 ảnh**; riêng bạc lá chỉ đúng 2/40.

Khi phát hiện viền ảnh màu trắng, ứng dụng sẽ cảnh báo **Ảnh khác dữ liệu huấn luyện**.

### "Chưa kết luận được" nghĩa là gì?
Mặc định ứng dụng gộp hai mô hình ResNet-50 và ViT-S/16. Thông báo này xuất hiện khi **hai mô hình chọn hai bệnh khác nhau**.

Trong thử nghiệm, khi hai mô hình đồng ý thì đúng 92,3%, còn khi bất đồng chỉ đúng **173/321** ảnh (53,9%). Vì vậy ứng dụng không đưa ra kết luận. Hãy chụp gần một lá, rõ nét hơn rồi thử lại.

### Kết quả ảnh của tôi nên đọc thế nào?
Đọc theo thứ tự:

1. **Có cảnh báo màu cam không?** Nếu có, hãy thận trọng.
2. **Nhãn đứng đầu và xác suất** của nó.
3. **Chênh hạng 1–2:** càng nhỏ thì mô hình càng phân vân.
4. **Ổn định khi lật:** 4/4 là tốt.
5. **Grad-CAM:** vùng đỏ có nằm trên vết bệnh không.

Sau cùng, so với triệu chứng ở tab **Thông tin bệnh**. Nếu không khớp với lá thật, hãy tin vào quan sát và hỏi cán bộ kỹ thuật.

### Xác suất 90% có nghĩa là chắc chắn đúng 90% không?
Không hẳn. Đó là mức tự tin của mô hình, không phải bảo đảm. Với ảnh khác dữ liệu huấn luyện, mô hình có thể **rất tự tin mà vẫn sai**.

Dưới biểu đồ xác suất, ứng dụng cho biết trong thử nghiệm những ảnh có mức xác suất tương tự đã đúng bao nhiêu lần. Con số đó thực tế hơn, nhưng cũng chỉ đúng với ảnh giống dữ liệu đã học.

### Entropy trong kết quả là gì?
Entropy đo **độ bất định** của dự đoán, từ 0 đến 1:

- Gần **0**: mô hình dồn gần hết xác suất vào một nhãn.
- Gần **1**: các nhãn có xác suất ngang nhau, tức là mô hình không biết chọn nhãn nào.

Entropy thấp không bảo đảm kết quả đúng, nhưng entropy cao là lý do để chụp lại ảnh.

### "Ổn định khi lật" nghĩa là gì?
Ứng dụng dự đoán 4 bản của cùng một ảnh: ảnh gốc, lật ngang, lật dọc và lật cả hai. Bệnh không đổi khi lật ảnh, nên kết quả cũng nên giống nhau.

**4/4** là ổn định. Nếu thấp hơn, dự đoán phụ thuộc vào chi tiết ngẫu nhiên của ảnh và ứng dụng sẽ ghi **Chưa chắc chắn**.

### Grad-CAM dùng để làm gì?
Grad-CAM tô màu những vùng ảnh ảnh hưởng nhiều nhất đến dự đoán. **Vùng đỏ** là vùng quan trọng nhất.

- Vùng đỏ nằm trên vết bệnh: kết quả hợp lý hơn.
- Vùng đỏ nằm ở nền, tay hoặc mép ảnh: nên nghi ngờ kết quả.

Với ViT, bản đồ tính trên lưới 14×14 nên chỉ mang tính gần đúng.

### Tỷ lệ tổn thương được tính như thế nào?
Bạn khoanh quanh một lá, ứng dụng phân loại từng điểm ảnh theo màu thành **hoại tử, úa vàng hoặc còn xanh**, rồi tính tỷ lệ trên diện tích lá. Thanh **Độ nhạy** giúp chỉnh khi ứng dụng tô thiếu hoặc tô nhầm.

Đây là ước tính bằng ngưỡng màu, chưa đối chiếu với đo thủ công, và **không ảnh hưởng** đến nhãn bệnh được dự đoán.

### Khi nào nên bật "Chỉ dự đoán vùng đã khoanh"?
Chỉ khi ảnh có **nhiều lá mang bệnh khác nhau** và bạn muốn hỏi về một lá.

Với ảnh thông thường nên để tắt. Khi thử trên 430 ảnh, tự động cắt sát lá làm accuracy **giảm từ 90,2% xuống 80,0%**, vì mô hình đã học từ ảnh nguyên khung.

### Ứng dụng có lưu ảnh của tôi không?
Ứng dụng **không ghi ảnh ra đĩa**; ảnh chỉ nằm tạm trong bộ nhớ để xử lý.

- **Chạy trên máy của bạn:** ảnh không rời khỏi máy.
- **Bản trực tuyến:** ảnh được gửi đến máy chủ Streamlit để phân tích.

Nếu ảnh có người hoặc thông tin riêng tư, nên cắt bỏ trước khi tải lên bản trực tuyến.

### Ứng dụng nhận loại file ảnh nào?
Nhận **JPG, JPEG và PNG**, tối đa **20 MB** mỗi ảnh.

Ảnh HEIC của iPhone cần đổi sang JPG trước, hoặc chụp thẳng bằng mục **Chụp ảnh**. Nếu báo "Không đọc được ảnh", file có thể bị hỏng; hãy thử ảnh khác.

### Đưa ảnh không phải lá lúa vào thì sao?
Ứng dụng vẫn trả về một trong 6 nhãn, vì mô hình **không có lựa chọn "không phải lá lúa"**. Kết quả khi đó hoàn toàn vô nghĩa, kể cả khi xác suất cao.

Vì vậy chỉ nên dùng với ảnh lá lúa rõ ràng.

### Có thể dùng ứng dụng khi không có mạng không?
Có, nếu chạy trên máy. Cài Python 3.11 trở lên, tải mã nguồn rồi chạy:

```
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Trọng số mô hình đã có sẵn trong thư mục `weights/`. Sau khi cài xong, phần dự đoán và 100 câu hỏi này dùng được mà không cần mạng.

## Mô hình và dữ liệu

### Ứng dụng chính xác đến mức nào?
Hai con số cần nhớ:

- **87,4%** trên ảnh cùng nguồn với dữ liệu đã học (5-fold cross-validation, 2.516 ảnh).
- **53,3%** trên nguồn ảnh chưa từng học (520 ảnh).

Ảnh bạn tự chụp gần với trường hợp thứ hai hơn, nên hãy coi kết quả là **gợi ý ban đầu**, không phải chẩn đoán.

### Vì sao ảnh tự chụp hay bị dự đoán sai?
Máy ảnh, ánh sáng, giống lúa, giai đoạn bệnh và khoảng cách chụp của bạn khác với ảnh huấn luyện. Mô hình một phần học cả những đặc điểm riêng của từng bộ ảnh, nên gặp nguồn mới thì giảm chính xác.

Trên nguồn chưa từng học, lá khỏe đúng 91/91 và đốm nâu 118/138, nhưng đạo ôn chỉ 17/125 và cháy bìa lá 13/94.

### Mô hình nào tốt nhất?
Trong 5-fold cross-validation:

| Mô hình | Accuracy |
|---|---|
| Gộp ResNet-50 + ViT-S/16 (mặc định) | **87,4%** |
| ViT-S/16 | 86,3% |
| ResNet-50 | 85,3% |
| EfficientNet-B0 | 73,4% |
| CNN tự xây dựng | 71,7% |

Chênh lệch giữa ViT-S/16 và ResNet-50 **không có ý nghĩa thống kê** (McNemar, p = 0,16).

### Vì sao mặc định lại gộp hai mô hình?
Vì hai mô hình có cấu trúc khác nhau nên thường sai ở những ảnh khác nhau. Lấy trung bình xác suất cho accuracy **87,4%**, cao hơn mô hình đơn tốt nhất là 86,3% (p = 0,012).

Lợi ích lớn hơn là biết **khi nào không nên tin**: nếu hai mô hình bất đồng, ứng dụng báo chưa kết luận được.

### Bệnh nào ứng dụng nhận tốt nhất và kém nhất?
Tỷ lệ phát hiện đúng (recall) của mô hình gộp trong 5-fold cross-validation:

| Nhãn | Recall |
|---|---|
| Lá khỏe | 99,6% |
| Khô vằn | 93,0% |
| Đốm nâu | 90,3% |
| Bạc lá | 82,4% |
| Cháy bìa lá | 75,3% |
| Đạo ôn | 68,9% |

Hãy thận trọng nhất khi kết quả là **đạo ôn** hoặc **cháy bìa lá**.

### Dữ liệu huấn luyện lấy từ đâu?
2.516 ảnh gốc từ 4 nguồn công khai:

- **Rice Disease Dataset** (Kaggle): 867 ảnh
- **Sethy và cộng sự, 2020:** 204 ảnh
- **RiceLeafBD:** 925 ảnh
- **IoT-RiceMobileNet:** 520 ảnh

Bộ **UCI** (80 ảnh nền trắng) chỉ dùng để kiểm tra. Ứng dụng chưa được kiểm chứng riêng trên ảnh chụp ở ruộng Việt Nam.

### Mỗi bệnh có bao nhiêu ảnh?
| Nhãn | Số ảnh |
|---|---|
| Đốm nâu | 698 |
| Bạc lá | 558 |
| Lá khỏe | 523 |
| Khô vằn | 284 |
| Đạo ôn | 283 |
| Cháy bìa lá | 170 |

Dữ liệu mất cân bằng, nên khi huấn luyện, nhãn ít ảnh được gán trọng số lớn hơn, và báo cáo dùng thêm macro F1 bên cạnh accuracy.

### 5-fold cross-validation theo nhóm ảnh là gì?
Dữ liệu được chia thành 5 phần. Mỗi vòng dùng 3 phần để học, 1 phần để chọn epoch và 1 phần để kiểm tra. Sau 5 vòng, mỗi ảnh được kiểm tra đúng một lần.

**Theo nhóm** nghĩa là các ảnh chụp cùng một lá hoặc rất giống nhau luôn nằm chung một phần, để mô hình không được kiểm tra trên lá đã thấy khi học.

### Vì sao không chia dữ liệu ngẫu nhiên?
Nhiều ảnh chụp cùng một lá, cách nhau vài giây. Nếu chia ngẫu nhiên, ảnh của cùng một lá nằm ở cả phần học lẫn phần kiểm tra, khiến điểm số cao giả.

Với ViT-S/16, chia ngẫu nhiên cho **92,4%**, còn chia theo nhóm chỉ **86,3%**. Phần chênh 6,1 điểm đó không phản ánh năng lực thật của mô hình.

### Fine-tune từ ImageNet nghĩa là gì?
ResNet-50, EfficientNet-B0 và ViT-S/16 đã được học trước trên **ImageNet**, một bộ ảnh rất lớn về đồ vật, con vật và cây cối. Nhóm lấy các mô hình đó và **huấn luyện tiếp** trên ảnh lá lúa.

Cách này hợp với bộ dữ liệu nhỏ, vì mô hình đã biết nhận ra cạnh, màu và hoa văn. CNN tự xây dựng học từ đầu nên chỉ đạt 71,7%.

### Accuracy, precision, recall và F1 khác nhau thế nào?
- **Accuracy:** tỷ lệ ảnh dự đoán đúng trên tổng số ảnh.
- **Precision:** khi ứng dụng nói là đạo ôn, bao nhiêu phần trăm đúng là đạo ôn.
- **Recall:** trong các lá đạo ôn thật, ứng dụng tìm ra bao nhiêu phần trăm.
- **F1:** trung bình điều hòa của precision và recall.

**Macro F1** lấy trung bình F1 của 6 nhãn, coi mọi nhãn quan trọng như nhau dù số ảnh khác nhau.

### Vì sao hai lá giống nhau lại cho kết quả khác nhau?
Góc chụp, ánh sáng, độ nét hoặc nền khác nhau có thể đủ để đổi kết quả, nhất là khi các nhãn có xác suất gần nhau.

Hãy chụp **3–5 lá** ở nhiều chỗ trong ruộng. Nếu phần lớn cùng một nhãn và khớp với triệu chứng thì đáng tin hơn; nếu mỗi ảnh một kiểu thì chưa nên kết luận.

### Kết quả của ứng dụng có thay được cán bộ kỹ thuật không?
**Không.** Ứng dụng chỉ biết 6 nhãn, chỉ nhìn một ảnh, và không biết giống lúa, thời tiết, phân bón hay tình hình cả ruộng. Trên nguồn ảnh mới, thử nghiệm chỉ đúng 53,3%.

Hãy dùng ứng dụng để có hướng kiểm tra ban đầu và để tìm hiểu về bệnh, rồi xác nhận với cán bộ kỹ thuật trước khi phun thuốc hoặc xử lý cả ruộng.

## Nguồn tham khảo

Thông tin bệnh tổng hợp từ các tài liệu dưới đây và kiến thức canh tác phổ biến, chưa được chuyên gia bảo vệ thực vật thẩm định.

- Bạc lá: [Crop Genebank Knowledge Base, CGIAR](https://cropgenebank.sgrp.cgiar.org/index.php/management-mainmenu-433/stogs-mainmenu-238/rice/guidelines/bacteria), [Pacific Pests and Pathogens, số 418](https://apps.lucidcentral.org/ppp_v9/pdf/web_full/rice_bacterial_leaf_blight_418.pdf), [TNAU Agritech](https://agritech.tnau.ac.in/expert_system/paddy/cpdisblb.html)
- Đốm nâu: [Pacific Pests, Pathogens and Weeds, số 427](https://apps.lucidcentral.org/pppw_v10/text/web_full/entities/rice_brown_leaf_spot_427.htm)
- Cháy bìa lá: [TNAU Agritech](https://agritech.tnau.ac.in/expert_system/paddy/cpdisleafscald.html), [Sở Nông nghiệp Sri Lanka](https://doa.gov.lk/rrdi_ricediseases_leafscald)
- Khô vằn: [American Phytopathological Society](https://apsnet.org/edcenter/pdlessons/Pages/RiceSheath.aspx), [University of Arkansas](https://uaex.uada.edu/publications/pdf/FSA7583.pdf)
- Đạo ôn và canh tác: [Cục Bảo vệ thực vật](https://www.ppd.gov.vn/FileUpload/Documents/BVTV/21.08.17_Luu%20y%20dao%20on.doc), [Báo Nông nghiệp và Môi trường](https://nongnghiepmoitruong.vn/quan-ly-benh-dao-on-hai-lua-d240192.html)
