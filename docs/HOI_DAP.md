# 155 câu hỏi đáp về bệnh lá lúa

Trang **Hỏi đáp** của ứng dụng đọc trực tiếp file này. Mỗi dòng `##` là một chủ đề, mỗi dòng `###` là một câu hỏi, phần bên dưới là câu trả lời. Sửa hoặc thêm câu hỏi ở đây rồi khởi động lại ứng dụng.

Số liệu về mô hình lấy từ [`results/metrics.json`](../results/metrics.json); nếu huấn luyện lại thì cần cập nhật các câu có số liệu. Các chủ đề **Báo cáo 1–4** đi theo từng mục của [báo cáo Word](../Bao_cao_Phan_loai_benh_la_lua.docx); sửa báo cáo thì sửa cả ở đây.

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

Trọng số mô hình đã có sẵn trong thư mục `weights/`. Sau khi cài xong, phần dự đoán và bộ câu hỏi này dùng được mà không cần mạng.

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

## Báo cáo 1: Đặt vấn đề

### Mục 1.1: Vì sao chọn đề tài phân loại bệnh lá lúa?
- Lúa là cây lương thực chủ lực. Năm 2025 Việt Nam xuất khẩu hơn 8 triệu tấn gạo, khoảng 4,1 tỷ USD.
- Sâu và bệnh hại ước tính làm mất khoảng **25–41%** sản lượng lúa toàn cầu.
- Phần lớn bệnh thể hiện triệu chứng đầu tiên trên lá, nhưng chẩn đoán bằng mắt tốn công, phụ thuộc người quan sát và dễ nhầm.

Mô hình học sâu nhận diện bệnh từ ảnh có thể hỗ trợ chẩn đoán nhanh và nhất quán hơn.

### Mục 1.1: Các nghiên cứu trước đạt kết quả thế nào?
| Nghiên cứu | Phương pháp | Accuracy |
|---|---|---|
| Prajapati và cộng sự | Đặc trưng màu, hình dạng, kết cấu + SVM | 73,33% (kiểm tra) |
| Mehnaz và Islam | So sánh CNN, Transformer, SVM | 91,50% (ResNet-50) |
| Nguyễn Đình Công | CNN gọn nhẹ trên điện thoại | 99,21% |
| Vũ Huy Lượng, Nguyễn Thị Mai Phương | K-means lọc dữ liệu + MobileNetV3 | 87,69% |
| Luu và cộng sự | ResNet50, MobileNetV3 | 100% |

Các con số này **không so sánh trực tiếp được** với nhau hay với đề tài, vì dữ liệu, số lớp và cách chia tập kiểm tra đều khác.

### Mục 1.1: Đề tài khác gì so với các nghiên cứu trước?
Kết quả các nghiên cứu trước chênh lệch lớn, từ 73% đến 100%, và phụ thuộc nhiều vào cách đánh giá. Vì vậy đề tài chú trọng **quy trình đánh giá**:

- Không dùng ảnh tăng cường để kiểm tra.
- Ảnh chụp cùng một lá không nằm ở cả tập huấn luyện lẫn tập kiểm tra.
- Đo riêng mức accuracy bị thổi phồng khi chia dữ liệu ngẫu nhiên.
- Thử mô hình trên một nguồn ảnh không dùng khi huấn luyện.

### Mục 1.1: Vì sao dùng bốn bộ dữ liệu thay vì một?
Ban đầu nhóm chỉ dùng bộ Kaggle: accuracy đạt 77,5% khi kiểm định chéo, nhưng chỉ đúng **45,6%** trên ảnh của một nguồn khác. Vì vậy nhóm bổ sung Sethy, RiceLeafBD và IoT-RiceMobileNet để ảnh đa dạng hơn về nơi chụp, máy ảnh và cách chụp.

Phần lớn ảnh chụp ngoài ruộng, nền phức tạp, sát với thực tế, và có cả lớp lá khỏe.

### Mục 1.2: Mục tiêu, đầu vào và đầu ra của bài toán là gì?
- **Đầu vào:** một ảnh màu RGB chụp lá lúa.
- **Đầu ra:** xác suất của 6 lớp; lớp có xác suất cao nhất là kết quả.
- **Loại bài toán:** phân loại ảnh đa lớp, mỗi ảnh thuộc đúng một lớp.

Các mục tiêu thực nghiệm:

1. So sánh CNN, ResNet, EfficientNet và Vision Transformer trên cùng dữ liệu và quy trình.
2. Đạt accuracy cao hơn rõ rệt mức cơ sở 27,7%.
3. Tìm lớp khó nhất, các cặp hay nhầm và nguyên nhân.
4. Đo mức accuracy bị thổi phồng khi chia ngẫu nhiên.
5. Đo accuracy trên nguồn ảnh mới.

### Mục 1.2: Mức cơ sở 27,7% là gì?
Là accuracy khi **luôn đoán lớp đông nhất** (đốm nâu) mà không cần nhìn ảnh: 698 / 2.516 = 27,7%.

Mô hình phải vượt xa mức này mới chứng tỏ đã học được gì. Cả bốn mô hình đều đạt, thấp nhất là CNN với 71,7%.

### Mục 1.3: Đề tài đã thực hiện những công việc gì?
1. **Dữ liệu:** gộp bốn bộ, bỏ ảnh tăng cường sẵn, bản xoay, lật, ảnh hỏng và ảnh trùng; gom nhóm ảnh gần giống.
2. **Mô hình:** một CNN tự thiết kế và ba mô hình học chuyển giao (ResNet-50, EfficientNet-B0, ViT-S/16).
3. **Huấn luyện và đánh giá:** 5-fold cross-validation theo nhóm ảnh.
4. **Phân tích:** từng lớp, confusion matrix, kiểm định thống kê, Grad-CAM, ảnh sai, cách chia dữ liệu, gộp mô hình và nguồn ảnh mới.

### Mục 1.4: Đề tài có ý nghĩa gì?
- **Khoa học:** so sánh các kiến trúc học sâu khi dữ liệu ít, và đo được cách chia dữ liệu làm thay đổi kết quả đến mức nào.
- **Ứng dụng:** là bước đầu cho công cụ hỗ trợ chẩn đoán trên điện thoại, giúp nông dân có thông tin tham khảo sớm.

Mô hình chỉ **hỗ trợ**, không thay thế kết luận của cán bộ bảo vệ thực vật.

## Báo cáo 2: Phương pháp nghiên cứu

### Mục 2.1: Mô hình học ảnh từ những nguồn dữ liệu nào?
Từ **2.516 ảnh gốc** của **bốn bộ dữ liệu công khai**, số ảnh sau khi làm sạch:

| Nguồn | Bạc lá | Đốm nâu | Lá khỏe | Đạo ôn | Cháy bìa lá | Khô vằn | Tổng |
|---|---|---|---|---|---|---|---|
| Kaggle (Rice Disease Dataset) | 89 | 141 | 184 | 93 | 76 | 284 | **867** |
| Sethy và cộng sự | 63 | 76 | – | 65 | – | – | **204** |
| RiceLeafBD (Bangladesh) | 334 | 343 | 248 | – | – | – | **925** |
| IoT-RiceMobileNet | 72 | 138 | 91 | 125 | 94 | – | **520** |
| **Tổng** | 558 | 698 | 523 | 283 | 170 | 284 | **2.516** |

- **Khô vằn** chỉ có trong bộ Kaggle.
- Ba bộ Sethy, RiceLeafBD và IoT-RiceMobileNet có giấy phép CC BY 4.0; trang của bộ Kaggle không nêu giấy phép và người gán nhãn.
- 80 ảnh nền trắng của bộ Rice Leaf Diseases (UCI) **không dùng để học**, chỉ để kiểm tra.

### Mục 2.1: Dữ liệu được làm sạch như thế nào?
Từ 10.139 ảnh thuộc 6 nhãn, còn lại **2.516 ảnh gốc**:

1. Bỏ 2.931 ảnh `aug_…` của Kaggle, vì đó là bản biến đổi sẵn của ảnh gốc.
2. Bỏ 31 ảnh trùng tuyệt đối trong bộ Kaggle bằng mã MD5.
3. Ở ba bộ còn lại, bỏ bản xoay, lật và ảnh gần trùng bằng độ tương đồng đặc trưng.
4. Bỏ ảnh cùng nhóm với bộ ảnh nền trắng dùng để kiểm tra.

Bộ Sethy giảm nhiều nhất: 4.624 ảnh còn 204, vì phần lớn là bản xoay và lật.

### Mục 2.1: Ảnh gần giống nhau được gom nhóm thế nào?
Mỗi ảnh được đổi thành vector đặc trưng của EfficientNet-B0 (ImageNet), lấy trung bình trên 8 bản xoay và lật, rồi so bằng cosine:

- **Từ 0,96:** coi là cùng một ảnh; ở ba bộ mới chỉ giữ bản có độ phân giải cao nhất.
- **Từ 0,92**, hoặc chụp cách nhau **không quá 10 giây:** xếp cùng nhóm.

Kết quả là 2.516 ảnh thuộc **1.670 nhóm**. Hai ngưỡng này được chọn bằng cách quan sát các cặp ảnh, đây là một hạn chế của đề tài.

### Mục 2.1: Mỗi vòng kiểm định chéo chia dữ liệu ra sao?
| Tập | Số ảnh | Vai trò |
|---|---|---|
| Train | 1.426–1.569 (khoảng 60%) | Cập nhật trọng số |
| Validation | 472–547 (khoảng 20%) | Chọn epoch tốt nhất |
| Test | 472–547 (khoảng 20%) | Đánh giá, không dùng khi huấn luyện |

Nhóm dùng `StratifiedGroupKFold`: mỗi nhóm ảnh chỉ nằm trong một phần, còn tỷ lệ lớp và nguồn được giữ gần đều. Sau 5 vòng, mỗi ảnh được kiểm tra đúng một lần.

### Mục 2.1: Dữ liệu mất cân bằng được xử lý thế nào?
Đốm nâu có 698 ảnh, cháy bìa lá chỉ 170, chênh khoảng 4 lần.

- **Biện pháp chính:** hàm mất mát cross-entropy có **trọng số lớp**. Đoán sai lớp ít ảnh bị phạt nặng hơn (mục 2.4).
- **Hỗ trợ:** chia dữ liệu phân tầng để mỗi phần có tỷ lệ lớp gần nhau, và báo cáo F1 macro bên cạnh accuracy.

Nhóm **không dùng** oversampling, undersampling hay focal loss. Biện pháp này chỉ giảm nhẹ vấn đề: với mô hình gộp, F1 của cháy bìa lá là 73,6%, còn đốm nâu là 91,3%.

### Mục 2.2: Ảnh được tiền xử lý thế nào trước khi vào mô hình?
1. Đổi kích thước về **224×224**, kênh màu RGB.
2. Đưa giá trị điểm ảnh về khoảng 0–1.
3. Chuẩn hóa theo trung bình và độ lệch chuẩn của **ImageNet**, vì ba mô hình học chuyển giao đã học với cách chuẩn hóa này.

Nhãn được mã hóa thành số từ 0 đến 5. Ứng dụng web dùng đúng các bước này khi dự đoán.

### Mục 2.2: Tăng cường dữ liệu gồm những phép nào?
Chỉ áp dụng cho tập **train**, sinh ngẫu nhiên lại ở mỗi epoch:

- Cắt ngẫu nhiên, giữ 70–100% diện tích
- Lật ngang và lật dọc
- Xoay ±15°
- Đổi độ sáng, tương phản, bão hòa ±20%
- Đổi sắc độ rất ít (±2%), vì màu vết bệnh là dấu hiệu chẩn đoán

Các phép này áp dụng như nhau cho mọi lớp, nên **không phải** biện pháp cân bằng dữ liệu.

### Mục 2.2: Vì sao không tách lá khỏi nền?
Nền ruộng cũng có màu xanh nên không tách lá đáng tin cậy được bằng ngưỡng màu. Mô hình nhận toàn bộ khung hình và phải tự học cách bỏ qua nền.

Mặt trái là ở một số ảnh, mô hình dựa vào bối cảnh thay vì vết bệnh (mục 3.4).

### Mục 2.2: Nhóm ảnh lẫn nhãn là gì?
Có **17 nhóm (265 ảnh)** gồm các ảnh rất giống nhau hoặc chụp gần như cùng lúc nhưng lại mang nhãn khác nhau. Nguyên nhân có thể là lá mắc nhiều bệnh, nhiều lá được chụp liền nhau, hoặc nhãn chưa chính xác.

Nhóm giữ nguyên nhãn gốc. ViT-S/16 chỉ đúng **44,5%** trên các ảnh này, còn 2.251 ảnh còn lại đúng **91,2%**.

### Mục 2.3: Bốn mô hình khác nhau thế nào?
| Mô hình | Tham số | Khởi tạo | Ý tưởng chính |
|---|---|---|---|
| CNN tự xây dựng | 0,39 triệu | Ngẫu nhiên | Tích chập cục bộ, mạng nông |
| ResNet-50 | 23,52 triệu | ImageNet-1k | Kết nối tắt, mạng sâu |
| EfficientNet-B0 | 4,02 triệu | ImageNet-1k | MBConv, co giãn cân đối |
| ViT-S/16 | 21,60 triệu | ImageNet-1k | Tự chú ý trên các mảnh ảnh |

### Mục 2.3: CNN tự xây dựng có cấu trúc thế nào?
Gồm **4 khối** Conv 3×3 – BatchNorm – ReLU – MaxPool với 32, 64, 128 và 256 kênh, sau đó là gộp trung bình toàn cục, dropout 0,3 và lớp phân loại.

Mô hình học từ đầu, đóng vai trò **đối chứng** để biết có thực sự cần học chuyển giao hay không.

### Mục 2.3: Kết nối tắt trong ResNet-50 có tác dụng gì?
Mỗi khối chỉ học phần dư F(x) và cho đầu ra **F(x) + x**. Phần x đi thẳng qua khối, nên gradient truyền được qua nhiều lớp và mạng 50 lớp vẫn huấn luyện ổn định.

### Mục 2.3: ViT-S/16 xử lý ảnh như thế nào?
Ảnh 224×224 được chia thành **196 mảnh 16×16** (14×14 mảnh), mỗi mảnh như một "từ" đưa vào Transformer. Cơ chế tự chú ý cho phép mọi mảnh trao đổi thông tin trực tiếp, nên mô hình nhìn được vết bệnh trên toàn lá ngay từ lớp đầu.

CNN thì ngược lại, nhìn từng vùng nhỏ rồi mới mở rộng dần.

### Mục 2.4: Các tham số huấn luyện là gì?
| Tham số | CNN | Ba mô hình học chuyển giao |
|---|---|---|
| Số epoch | 40 | 20 |
| Batch size | 12 | 12 |
| Tối ưu | AdamW, weight decay 0,05 | AdamW, weight decay 0,05 |
| Tốc độ học thân mạng | 0,001 | 0,0001 |
| Tốc độ học lớp phân loại | 0,001 | 0,001 |
| Lịch giảm tốc độ học | Cosine | Cosine |
| Làm trơn nhãn | 0,1 | 0,1 |

Thân mạng đã học sẵn nên dùng tốc độ học nhỏ hơn 10 lần, để không làm mất kiến thức từ ImageNet. Epoch được chọn theo **validation loss thấp nhất**.

### Mục 2.4: Trọng số lớp được tính thế nào?
**Trọng số của lớp = N / (6 × n)**, với N là số ảnh train, n là số ảnh train của lớp đó. Ví dụ ở vòng 1 (N = 1.426):

| Lớp | Ảnh train | Trọng số |
|---|---|---|
| Đốm nâu | 422 | 0,56 |
| Bạc lá | 305 | 0,78 |
| Lá khỏe | 266 | 0,89 |
| Khô vằn | 171 | 1,39 |
| Đạo ôn | 159 | 1,49 |
| Cháy bìa lá | 103 | **2,31** |

Trọng số chỉ tính trên tập train của từng vòng nên không rò rỉ thông tin từ tập test. Đoạn mã nằm ở hàm `run` trong `src/train.py`. Nhóm chưa chạy đối chứng không dùng trọng số, nên chưa biết nó giúp tăng bao nhiêu.

### Mục 2.4: Vì sao không dùng oversampling?
Oversampling lặp lại ảnh của lớp ít nên dễ quá khớp. Undersampling thì bỏ bớt ảnh, trong khi dữ liệu vốn đã ít. Trọng số lớp giữ nguyên dữ liệu và cài đặt đơn giản.

Đây là lựa chọn thiết kế; nhóm chưa chạy thí nghiệm so sánh các cách này.

### Mục 2.4: F1 macro và AUC được tính thế nào?
Với mỗi lớp:

- **Precision** = TP / (TP + FP)
- **Recall** = TP / (TP + FN)
- **F1** = 2 × Precision × Recall / (Precision + Recall)

**F1 macro** là trung bình cộng F1 của 6 lớp, nên lớp ít ảnh cũng quan trọng như lớp nhiều ảnh. **AUC** tính theo kiểu một lớp so với phần còn lại, rồi lấy trung bình 5 vòng.

### Mục 2.4: Khoảng tin cậy 95% được tính thế nào?
Bằng **bootstrap theo nhóm ảnh**: lấy mẫu lại các nhóm (có hoàn lại) 5.000 lần, mỗi lần tính accuracy, rồi lấy khoảng chứa 95% giá trị ở giữa.

Lấy mẫu theo nhóm chứ không theo từng ảnh, vì các ảnh cùng một lá không độc lập với nhau. Ví dụ ViT-S/16 đạt 86,3%, khoảng tin cậy 80,6–90,6%.

## Báo cáo 3: Kết quả và thảo luận

### Mục 3.1: Kết quả chung của bốn mô hình thế nào?
| Mô hình | Accuracy | Khoảng tin cậy 95% | F1 macro | AUC |
|---|---|---|---|---|
| ViT-S/16 | **86,3%** | 80,6–90,6% | 82,8% | 0,961 |
| ResNet-50 | 85,3% | 79,6–89,5% | 82,6% | 0,962 |
| EfficientNet-B0 | 73,4% | 67,9–78,1% | 69,9% | 0,928 |
| CNN | 71,7% | 66,7–76,5% | 68,4% | 0,917 |

Ở hai mô hình dẫn đầu, F1 macro thấp hơn accuracy khoảng 3 điểm, vì các lớp ít ảnh bị nhận diện kém hơn.

### Mục 3.1: Kiểm định McNemar dùng để làm gì?
Để biết chênh lệch giữa hai mô hình là **thật hay chỉ do ngẫu nhiên**. Kiểm định này phù hợp vì các mô hình cùng dự đoán trên đúng 2.516 ảnh.

Cách làm là bỏ qua ảnh cả hai cùng đúng hoặc cùng sai, chỉ xét ảnh mà **đúng một mô hình** đoán đúng. Nếu hai mô hình ngang nhau, số ảnh này sẽ chia gần đều cho hai bên.

| Cặp (A và B) | Chỉ A đúng | Chỉ B đúng | p |
|---|---|---|---|
| ResNet-50 và ViT-S/16 | 122 | 146 | 0,16 |
| CNN và EfficientNet-B0 | 289 | 332 | 0,09 |
| CNN và ResNet-50 | 112 | 454 | < 0,001 |
| CNN và ViT-S/16 | 101 | 467 | < 0,001 |
| ResNet-50 và EfficientNet-B0 | 396 | 97 | < 0,001 |
| EfficientNet-B0 và ViT-S/16 | 98 | 421 | < 0,001 |

Vậy ResNet-50 và ViT-S/16 đều hơn hai mô hình còn lại, nhưng chưa đủ bằng chứng để nói mô hình nào trong hai mô hình này tốt hơn.

### Mục 3.1: Giá trị p = 0,16 được tính thế nào?
Giống bài toán tung đồng xu 268 lần:

1. Có 122 + 146 = **268** ảnh mà chỉ một mô hình đúng. Nếu hai mô hình ngang nhau, mỗi bên đúng khoảng 134 ảnh.
2. Theo phân phối nhị thức B(268; 0,5), xác suất một bên chỉ đúng 122 ảnh hoặc ít hơn là khoảng 0,08.
3. Tính cả hai phía: p = 2 × 0,08 = **0,16**.

Kiểm tra lại bằng phân phối chuẩn: z = (12 − 0,5) / √67 ≈ 1,40, chưa vượt 1,96 nên không đạt mức ý nghĩa 5%.

Trong mã nguồn: `binomtest(122, 268).pvalue`.

### Mục 3.1: p = 0,16 có nghĩa là hai mô hình bằng nhau không?
**Không.** Nó chỉ có nghĩa là chưa đủ bằng chứng để nói chúng khác nhau.

Cũng không nên nói "có 16% khả năng hai mô hình bằng nhau". p là xác suất gặp mức chênh lệch như vậy hoặc lớn hơn, **khi giả sử** hai mô hình ngang nhau.

### Mục 3.1: Kiểm định McNemar có hạn chế gì?
- Kiểm định giả định các ảnh **độc lập**, trong khi dữ liệu có nhiều ảnh gần giống nhau, nên p chỉ mang tính tham khảo.
- Nhóm so sánh 6 cặp mà chưa hiệu chỉnh. Nếu dùng hiệu chỉnh Bonferroni với ngưỡng 0,05 / 6 ≈ 0,008, các kết luận vẫn giữ nguyên.

### Mục 3.1: Kết quả giữa các vòng có ổn định không?
Dao động khá nhiều. ViT-S/16 từ 78,5% đến 89,4%, ResNet-50 từ 78,1% đến 90,1%. Vòng 2 thấp nhất ở cả bốn mô hình.

Nếu chỉ chia dữ liệu một lần, kết luận sẽ phụ thuộc nhiều vào may rủi. Đó là lý do cần kiểm định chéo.

### Mục 3.1: Vì sao EfficientNet-B0 có kết quả thấp?
Mô hình đạt 92,9% trên tập train nhưng chỉ khoảng 74% trên validation, dấu hiệu của **quá khớp**. Một nguyên nhân có thể là tốc độ học và số epoch dùng chung chưa phù hợp với kiến trúc này.

Kết quả chỉ phản ánh cấu hình đã thử, không có nghĩa EfficientNet nói chung kém hơn.

### Mục 3.1: Thời gian huấn luyện và dự đoán của mỗi mô hình?
| Mô hình | Huấn luyện mỗi vòng (GPU) | Dự đoán (CPU) |
|---|---|---|
| CNN | 589 giây | 7 ms/ảnh |
| EfficientNet-B0 | 711 giây | 15 ms/ảnh |
| ResNet-50 | 847 giây | 32 ms/ảnh |
| ViT-S/16 | 414 giây | 36 ms/ảnh |

Hai mô hình được huấn luyện song song trên một GPU, nên thời gian dài hơn khi chạy riêng.

### Mục 3.2: Mô hình hay nhầm những bệnh nào với nhau (confusion matrix)?
Mỗi hàng là nhãn thật, mỗi cột là nhãn dự đoán; đường chéo là số ảnh đúng. ViT-S/16 sai 345 ảnh, nhầm nhiều nhất là:

- **Bạc lá và đạo ôn:** 79 lỗi (23% tổng số lỗi)
- **Đốm nâu và đạo ôn:** 53 lỗi
- **Bạc lá và cháy bìa lá:** 50 lỗi

Đạo ôn được nhận đúng 192/283 ảnh; 30 ảnh bị đoán thành bạc lá và 30 ảnh thành đốm nâu.

### Mục 3.3: Lớp nào dễ và lớp nào khó nhận diện nhất?
Theo F1 của ViT-S/16:

| Lớp | Precision | Recall | F1 |
|---|---|---|---|
| Lá khỏe | 95,2% | 98,9% | **97,0%** |
| Đốm nâu | 90,7% | 91,0% | 90,8% |
| Khô vằn | 88,3% | 93,0% | 90,6% |
| Bạc lá | 84,9% | 80,5% | 82,6% |
| Đạo ôn | 69,8% | 67,8% | 68,8% |
| Cháy bìa lá | 67,1% | 67,1% | **67,1%** |

Lá khỏe và khô vằn có hình thái riêng. Đạo ôn và cháy bìa lá ít ảnh, và nhiều ảnh là lá vàng có mảng nâu, giống các bệnh khác.

### Mục 3.3: Ít ảnh có phải nguyên nhân duy nhất làm một lớp khó nhận diện?
**Không.** Đạo ôn (283 ảnh) và khô vằn (284 ảnh) có số ảnh gần bằng nhau, nhưng F1 của ViT-S/16 là 68,8% so với 90,6%.

Độ giống nhau giữa các triệu chứng, chất lượng nhãn và số nguồn ảnh cũng ảnh hưởng. Khô vằn chỉ có một nguồn, nên kết quả cao của lớp này chưa được kiểm chứng trên nguồn khác.

### Mục 3.4: Grad-CAM cho thấy mô hình nhìn vào đâu?
- Ở ảnh khô vằn đoán đúng, vùng nóng **trùng vết bệnh**.
- Ở ảnh bạc lá và đạo ôn đoán đúng với độ tin cậy 99–100%, phần lớn vùng nóng lại nằm trên **các lá phía sau**.

Vậy ở một số ảnh, mô hình dựa vào bối cảnh chụp thay vì triệu chứng. Một dự đoán đúng chưa chắc dựa trên lý do đúng.

### Mục 3.4: Những ảnh nào mô hình sai với độ tin cậy cao?
Trong 14 ảnh sai có độ tin cậy cao nhất của ViT-S/16 (mỗi nhóm lấy một ảnh), 10 ảnh thuộc bộ Kaggle và 8 ảnh liên quan đến đạo ôn:

- **7 ảnh** bị đoán thành cháy bìa lá, phần lớn là lá ngả vàng, khô ở chóp hoặc mép.
- **2 ảnh** đốm nâu bị đoán thành đạo ôn.
- **5 ảnh** là các lỗi khác.

Cả 14 ảnh đều có độ tin cậy trên 90%, nên **không thể chỉ dựa vào độ tin cậy** để loại dự đoán sai. Có 184 ảnh bị cả ba mô hình học chuyển giao đoán sai, nên được chuyên gia xem lại nhãn trước tiên.

### Mục 3.5: Cách chia dữ liệu ảnh hưởng thế nào đến kết quả?
Cùng ViT-S/16, cùng 2.516 ảnh và cùng tham số, chỉ khác cách chia:

| Cách chia | Accuracy | F1 macro |
|---|---|---|
| Theo nhóm ảnh | 86,3% | 82,8% |
| Ngẫu nhiên | 92,4% | 90,7% |

Chia ngẫu nhiên làm accuracy cao hơn **6,1 điểm**, chủ yếu vì mô hình được kiểm tra trên những lá đã gặp khi học. Đây gọi là **rò rỉ dữ liệu**. Khi chỉ dùng bộ Kaggle, mức chênh là 16,1 điểm.

### Mục 3.6: Gộp hai mô hình bằng trung bình xác suất là thế nào?
1. ResNet-50 và ViT-S/16 cùng dự đoán một ảnh, mỗi mô hình cho 6 xác suất.
2. Lấy trung bình từng lớp: **P = (P của ResNet + P của ViT) / 2**.
3. Chọn lớp có P cao nhất.

Ví dụ một ảnh **bạc lá** trong tập kiểm tra:

| Lớp | ResNet-50 | ViT-S/16 | Trung bình |
|---|---|---|---|
| Bạc lá | 9,7% | **62,5%** | **36,1%** |
| Đạo ôn | **40,0%** | 19,1% | 29,5% |
| Cháy bìa lá | 18,9% | 10,6% | 14,8% |
| Đốm nâu | 21,0% | 1,6% | 11,3% |
| Khô vằn | 8,6% | 4,9% | 6,7% |
| Lá khỏe | 1,9% | 1,3% | 1,6% |

ResNet-50 đoán sai nhưng không chắc chắn, ViT đoán đúng và chắc chắn hơn, nên kết quả gộp là đúng. Cách này không cần huấn luyện thêm.

### Mục 3.6: Gộp mô hình cải thiện được bao nhiêu?
| Cách dự đoán | Accuracy | F1 macro | p so với ViT-S/16 |
|---|---|---|---|
| ViT-S/16 | 86,3% | 82,8% | – |
| ResNet-50 + ViT-S/16 | **87,4%** | 84,6% | 0,012 |
| Thêm CNN | 87,1% | 84,7% | 0,080 |
| Thêm EfficientNet-B0 | 87,5% | 85,2% | 0,013 |
| Cả bốn mô hình | 86,9% | 84,6% | 0,230 |

Thêm EfficientNet-B0 chỉ đúng thêm 3 ảnh, nên nhóm chọn cách gộp hai mô hình vì đơn giản và nhanh hơn.

Mức tăng này nhỏ và cần hiểu thận trọng, vì nhóm chọn cách gộp trên chính các ảnh dùng để đánh giá.

### Mục 3.6: Vì sao không bỏ phiếu theo đa số?
Chỉ có hai mô hình, nên khi bất đồng sẽ hòa 1–1. Lấy trung bình xác suất tính đến cả **mức chắc chắn** của từng mô hình.

Dù vậy, trong 321 ảnh mà hai mô hình bất đồng, kết quả gộp chỉ đúng 173 ảnh (53,9%). Vì thế ứng dụng báo **Chưa kết luận được** ở trường hợp này.

### Mục 3.7: Kết quả theo từng nguồn ảnh thế nào?
Mô hình gộp, 5-fold:

| Nguồn | Số ảnh | Accuracy | Bạc lá nhận đúng |
|---|---|---|---|
| RiceLeafBD | 925 | 97,1% | 318/334 |
| Sethy | 204 | 95,6% | 59/63 |
| IoT-RiceMobileNet | 520 | 83,8% | 63/72 |
| Kaggle | 867 | **77,2%** | 20/89 |

Accuracy chung 87,4% cao một phần vì các nguồn thêm vào dễ hơn bộ Kaggle.

### Mục 3.7: Vì sao bạc lá của bộ Kaggle bị nhận sai nhiều?
Ảnh bạc lá của Kaggle thường là **lá vàng khô có mảng nâu**, còn ở ba nguồn kia thường là **vệt khô xám trắng dọc mép lá**. Mô hình chỉ nhận đúng 20/89 ảnh bạc lá Kaggle và đoán 47 ảnh thành đạo ôn.

Các nguồn có thể đã gán nhãn theo tiêu chí khác nhau. Điều này cần chuyên gia xác nhận.

### Mục 3.7: Mô hình được thử trên nguồn ảnh mới thế nào?
Nhóm bỏ toàn bộ ảnh **IoT-RiceMobileNet** và ảnh gần giống chúng khỏi tập huấn luyện, huấn luyện lại ResNet-50 và ViT-S/16, rồi thử mô hình gộp trên 520 ảnh này:

| Mô hình được học từ | Accuracy trên 520 ảnh IoT |
|---|---|
| Chỉ Kaggle | 45,6% |
| Kaggle, Sethy, RiceLeafBD | **53,3%** |
| Cả bốn nguồn, có IoT (5-fold) | 83,8% |

Thêm nguồn dữ liệu có ích, nhưng ảnh từ nguồn lạ vẫn khó hơn nhiều. Với ảnh người dùng tự chụp, khoảng 53% là ước lượng thực tế hơn 87,4%.

### Mục 3.7: Trên nguồn ảnh mới, lớp nào bị nhầm nhiều nhất?
| Lớp | Chỉ học Kaggle | Học ba nguồn | Hay bị nhầm thành |
|---|---|---|---|
| Lá khỏe | 91/91 | 91/91 | – |
| Đốm nâu | 113/138 | 118/138 | Bạc lá (12 ảnh) |
| Bạc lá | 4/72 | 38/72 | Lá khỏe (27 ảnh) |
| Đạo ôn | 4/125 | 17/125 | Đốm nâu (78 ảnh) |
| Cháy bìa lá | 25/94 | 13/94 | Bạc lá (44 ảnh) |

Cột cuối tính cho mô hình học ba nguồn. Cháy bìa lá giảm, có thể một phần vì hai nguồn thêm vào không có ảnh của lớp này.

### Mục 3.7: Vì sao accuracy giảm mạnh trên nguồn ảnh mới?
Đây là hiện tượng **lệch miền dữ liệu** (domain shift): nguồn mới khác về máy ảnh, ánh sáng, nền, cách chụp và có thể cả tiêu chí gán nhãn. Mô hình học một phần đặc điểm riêng của từng bộ ảnh, nên gặp bộ khác thì kém đi.

Đây là cách giải thích hợp lý; nhóm chưa có thí nghiệm tách riêng từng nguyên nhân.

### Mục 3.7: Gộp mô hình có giúp ích trên nguồn ảnh mới không?
**Không**, trong lần thử này. Trên 520 ảnh IoT-RiceMobileNet, ViT-S/16 riêng lẻ đúng 56,0%, ResNet-50 đúng 49,6%, còn gộp hai mô hình đúng 53,3%.

Đây mới là một lần thử trên một nguồn, nên chưa đủ để kết luận cho mọi trường hợp.

## Báo cáo 4: Kết luận và phụ lục

### Mục 4.1: Những kết luận chính của báo cáo là gì?
1. ViT-S/16 (86,3%) và ResNet-50 (85,3%) tốt nhất; khác biệt giữa hai mô hình chưa có ý nghĩa thống kê.
2. Hai mô hình này hơn CNN tự xây dựng khoảng 14 điểm, cho thấy học chuyển giao có lợi rõ rệt.
3. Lá khỏe, đốm nâu và khô vằn dễ nhận nhất; đạo ôn và cháy bìa lá khó nhất.
4. Chia dữ liệu ngẫu nhiên làm accuracy tăng giả 6,1 điểm.
5. Gộp hai mô hình đạt **87,4%**.
6. Trên nguồn ảnh chưa từng học chỉ đúng **53,3%**, chưa đủ để dùng thực tế.

### Mục 4.2: Đề tài đã đạt được các mục tiêu đề ra chưa?
| Mục tiêu | Mức độ | Ghi chú |
|---|---|---|
| So sánh bốn kiến trúc cùng quy trình | Đạt | 5-fold theo nhóm |
| Accuracy cao hơn mức cơ sở 27,7% | Đạt | Từ 71,7% đến 86,3% |
| Xác định lớp khó và nguyên nhân | Đạt | Confusion matrix, Grad-CAM, ảnh sai |
| Đo ảnh hưởng của cách chia dữ liệu | Đạt | Chia ngẫu nhiên tăng giả 6,1 điểm |
| Đo accuracy trên nguồn ảnh mới | Đạt | 53,3%, còn thấp so với nhu cầu thực tế |

### Mục 4.3: Đề tài còn những hạn chế nào?
- **Tổng quát hóa thấp:** accuracy chỉ 53,3% trên nguồn mới; chưa có ảnh chụp tại Việt Nam.
- **Nhãn chưa được kiểm chứng:** có 17 nhóm ảnh lẫn nhãn, và bạc lá của Kaggle khác hẳn các nguồn còn lại.
- **Mất cân bằng:** cháy bìa lá chỉ 170 ảnh; khô vằn chỉ có một nguồn.
- **Phương pháp:** chỉ một cách chia 5-fold với một hạt giống ngẫu nhiên, chưa dò tham số riêng cho từng mô hình; ngưỡng gom nhóm chọn bằng quan sát.

### Mục 4.4: Hướng phát triển tiếp theo là gì?
1. Nhờ chuyên gia xem lại nhãn, trước hết là bạc lá của Kaggle và các nhóm lẫn nhãn.
2. Thu thập ảnh ngoài đồng tại **Việt Nam**, nhất là đạo ôn, cháy bìa lá và khô vằn.
3. Thêm bước phát hiện hoặc phân đoạn lá trước khi phân loại.
4. Lặp lại kiểm định chéo với nhiều hạt giống ngẫu nhiên và dò tham số riêng.
5. Chưng cất tri thức sang CNN nhỏ để chạy trên điện thoại.

### Mục 5: Báo cáo dựa trên những tài liệu nào?
Báo cáo có 21 tài liệu tham khảo. Một số tài liệu chính:

- **Bệnh học lúa:** Ou, *Rice Diseases* (1985)
- **Mô hình:** He và cộng sự (ResNet, 2016), Tan và Le (EfficientNet, 2019), Dosovitskiy và cộng sự (ViT, 2021)
- **Đánh giá:** McNemar (1947), Selvaraju và cộng sự (Grad-CAM, 2017), Kapoor và Narayanan (rò rỉ dữ liệu, 2023)
- **Dữ liệu:** Kaggle (anshulm257), Sethy và cộng sự, RiceLeafBD, IoT-RiceMobileNet

Danh sách đầy đủ nằm ở mục 5 của báo cáo.

### Phụ lục: Mã nguồn gồm những tệp nào?
| Tệp | Chức năng |
|---|---|
| `data.py` | Đọc ảnh, chia 5-fold, tăng cường dữ liệu |
| `make_splits.py` | Loại ảnh trùng, gom nhóm, lưu cách chia |
| `models.py` | Định nghĩa bốn mô hình và cách gộp |
| `train.py` | Huấn luyện kiểm định chéo, thử trên nguồn mới |
| `evaluate.py` | Tính chỉ số, kiểm định McNemar, vẽ biểu đồ |
| `gradcam.py`, `error_analysis.py` | Grad-CAM và phân tích ảnh sai |
| `figures.py` | Vẽ hình minh họa dữ liệu |
| `predict.py` | Dự đoán một ảnh |
| `analysis.py`, `components.py` | Phân vùng tổn thương, chỉ số ảnh, khoanh vùng |
| `streamlit_app.py` | Ứng dụng web |

## Nguồn tham khảo

Thông tin bệnh tổng hợp từ các tài liệu dưới đây và kiến thức canh tác phổ biến, chưa được chuyên gia bảo vệ thực vật thẩm định.

- Bạc lá: [Crop Genebank Knowledge Base, CGIAR](https://cropgenebank.sgrp.cgiar.org/index.php/management-mainmenu-433/stogs-mainmenu-238/rice/guidelines/bacteria), [Pacific Pests and Pathogens, số 418](https://apps.lucidcentral.org/ppp_v9/pdf/web_full/rice_bacterial_leaf_blight_418.pdf), [TNAU Agritech](https://agritech.tnau.ac.in/expert_system/paddy/cpdisblb.html)
- Đốm nâu: [Pacific Pests, Pathogens and Weeds, số 427](https://apps.lucidcentral.org/pppw_v10/text/web_full/entities/rice_brown_leaf_spot_427.htm)
- Cháy bìa lá: [TNAU Agritech](https://agritech.tnau.ac.in/expert_system/paddy/cpdisleafscald.html), [Sở Nông nghiệp Sri Lanka](https://doa.gov.lk/rrdi_ricediseases_leafscald)
- Khô vằn: [American Phytopathological Society](https://apsnet.org/edcenter/pdlessons/Pages/RiceSheath.aspx), [University of Arkansas](https://uaex.uada.edu/publications/pdf/FSA7583.pdf)
- Đạo ôn và canh tác: [Cục Bảo vệ thực vật](https://www.ppd.gov.vn/FileUpload/Documents/BVTV/21.08.17_Luu%20y%20dao%20on.doc), [Báo Nông nghiệp và Môi trường](https://nongnghiepmoitruong.vn/quan-ly-benh-dao-on-hai-lua-d240192.html)
