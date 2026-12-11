# Ghi chú script · T005 · P1

## 1. Luật và ngưỡng thực chạy

Tất cả số đo lọc bán kính ngang ≤50 m, giữ box_id theo vị trí frame gốc.
`batch_report.json` và `batch_report_sau_sua.json` mỗi file có đúng 6 lô,
kể cả L-NONE vẫn chứa toàn bộ thống kê và kết quả từng luật. Không hardcode lo1/lo4/lo6.

- `batch_rule_base`, `batch_rule_ground`: n≥8, n_ground≥8; median đáy lệch median
  của các lô khác >0,25 m, đồng thời median(base-ground) lệch nền >0,20 m cùng dấu.
  Nếu có ít hơn 3 lô đối chứng đủ mẫu thì dùng REF_BASE và gap=0, không suy từ mẫu ít.
- `batch_rule_size`: n≥8, ít nhất 2/3 tỷ số median l/w/h cùng <0,90 hoặc >1,10,
  và tỷ lệ trong Bảng 4.3 thấp hơn median đối chứng >20 điểm %. Car có chuẩn dự phòng
  4,42/1,80/1,55 m. Không lấy tỷ lệ ngoài bảng riêng lẻ làm bằng chứng toàn lô.
- `batch_rule_xy`: grid [-0,8;+0,8] m bước 0,2, tinh chỉnh ±0,15 m bước 0,05.
  Tối đa hóa tổng log(1+số điểm/box), giảm ảnh hưởng xe gần nhiều điểm.
  Ít nhất 2 class (Car/Cyclist, n≥8) có |dịch|>0,30 m, gain điểm>1,25,
  gain log/box>0,15 và hai vector cách nhau ≤0,25 m mới bật L-XY.
- `batch_rule_yaw`: Cyclist so Car gần nhất ≤8 m; n_pairs≥5, tỷ lệ lệch>135°
  phải >40% và cao hơn median đối chứng ≥20 điểm %. Cần camera để xác nhận đầu/đuôi.
- `batch_rule_ecodes`: xuất rate_E2/E3/E6 và median đối chứng cho từng class.
  Chỉ là bằng chứng phụ, không tự đổi thành lỗi cả lô. E2>0,3 m so ground,
  E3 ngoài Bảng 4.3 nới 15%, E6<5 điểm. Ground là percentile 5 của vành 0–4 m,
  cần ≥12 điểm và hỗ trợ dày quanh giá trị đó; không coi thiếu ground là đạt chuẩn.

Kết quả trước sửa: lo1 L-XY (Car/Cyclist điểm tăng 1,447×/1,730× ở vector gần nhau),
lo4 L-SIZE (135 Car, 0% trong bảng), lo6 L-Z (Car base -1,230 m, gap +0,518 m).
Sau sửa: lo4/lo6 không còn cờ cả lô; lo1 còn L-Z trên Cyclist (gap +0,3135 m).
Đây là sàng lọc tự động, được đối chiếu bằng camera/Top/Side local; ground truth Coach giữ riêng để chấm.

## 2. Cảnh báo nhầm và cảnh báo chưa phân xử

Ngưỡng starter theo REF_BASE đơn lẻ báo Cyclist lo1/lo4 vì đáy -1,183/-1,139 m,
trong khi gap cục bộ trước sửa chỉ +0,209/+0,213 m và các lô có bias tương tự.
Chỉ áp tỷ lệ trong bảng<70% sẽ báo Car của cả lo1/lo2/lo3/lo5/lo6 dù median kích thước
không cùng co: đây là nguy cơ báo nhầm đã đo được, không dùng riêng để kết luận lỗi lô; các ca đã xem được ghi ở audit_log.csv/qc.csv.
Car lo2 có median tâm điểm dx=-0,48 m nhưng dịch grid chỉ cải thiện 1,006×, khác lo1.
Vì thế không tự sửa lo2 theo centroid: chỉ thấy mặt gần của xe có thể làm tâm điểm lệch.
Yaw lo3 7/17=41,18% nhưng chưa vượt nền thêm 20 điểm %, không đảo yaw cả class.
Pedestrian lo5 7/10 cờ E2, n nhỏ và có khả năng ground sai ở địa hình phức tạp.
Không gọi các giả thuyết này là false positive đã xác nhận. Cờ L-Z còn lại ở lo1
sau dịch có thể do mặt đất ước lượng thay đổi; cần Side/camera, không hạ tiếp z để ép hết cờ.

## 3. Bỏ sót và cách bù

Không xác nhận E1 đảo 180° từ hình học đối xứng, E4 sai class, E5 vật chưa có box,
E8 occluded. Xe đi ngược chiều thật cũng làm luật yaw bật nhầm.
Grid ±0,95 m không tìm được dịch lớn hơn; XY một class duy nhất có thể bị bỏ sót.
Median che mất nhóm thiểu số lỗi và baseline chỉ đáng tin khi phần lớn lô không cùng hỏng.
Coach xác nhận ground truth 6 lô là dữ liệu riêng để chấm, không công bố; vì vậy không tính precision/recall hay công sửa chuẩn từ bộ này.

Đã thực hiện kiểm nhanh từ local theo yêu cầu chủ repo: 31 lượt T4, 60 QC,
có AI hỗ trợ quan sát. `local/review_sheets` có đủ camera/Top/Side cho 90 card;
card 60 được xem lại thêm cam01/cam06 (tính thêm 1 lượt).
Kết quả xác nhận L-XY lo1, L-SIZE lo4, L-Z lo6. Không xác nhận L-YAW lo3.

Ca cảnh báo nhầm cụ thể: lo5 s05f17:p7 có gap≈0,486 m nhưng camera/Side cho thấy
xe thật ở nền cao sau dải cây; không hạ z theo ground của vành đường thấp.
Ca bỏ sót cụ thể: lo3 s05f12:p29 và s05f24:p6 mang nhãn Car nhưng ảnh cho thấy
người/xe máy; luật hình học không xác nhận E4. Cyclist lo5 s05f19:p23 có 512 điểm
nhưng cả cam01/cam06 cho thấy bụi cây: rule_points không bắt được E6 này.

Giới hạn: phép chiếu camera phụ thuộc calib và méo ảnh; box xa/che khuất được ghi
nhận xấp xỉ trong note. Không có Gold và không coi kết quả AI hỗ trợ là đối soát độc lập
của người học. Không tự suy E5=0 từ mẫu box có sẵn.
