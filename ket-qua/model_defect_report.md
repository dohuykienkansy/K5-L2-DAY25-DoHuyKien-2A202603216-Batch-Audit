# Báo cáo tín hiệu lỗi model · T005 · P1

## 1. Tóm tắt

36 frame, 1.060 box ≤50 m trước sửa. Script sinh 516 cờ E2/E3/E6 (một box có thể
nhiều cờ); sau ba phép thử còn 397 cờ. Đây là số cảnh báo, **không phải số lỗi thật**.
Ba lệch hình học được đối chiếu: lo1 dịch ngang, lo4 Car co kích thước, lo6 lệch z.
Không dùng bộ ground truth riêng của Coach để gán nguyên nhân hay tinh chỉnh tham số.
Các bản sửa đã được xem camera/Top/Side local; lo1 còn tín hiệu L-Z Cyclist cần diễn giải theo lỗi model, không sửa thêm z.

## 2. Class × khoảng cách × lô

Mỗi ô là **box có ít nhất 1 cờ tự động E2/E3/E6 / toàn bộ box** của ô đó,
không cộng trùng box nhiều mã. Dải: [0;15), [15;30), [30;50] m.
Nguồn `flags.csv` ghép `read_lot(data/lo*/prelabel.json)`; số đo nhãn, không ảnh dữ liệu.

| Lô | Class | <15 m | 15–30 m | 30–50 m |
| --- | --- | --- | --- | --- |
| lo1 | Car | 10/29 | 22/55 | 24/57 |
| lo1 | Cyclist | 7/9 | 23/35 | 8/25 |
| lo1 | Pedestrian | 0/1 | 2/3 | 4/5 |
| lo2 | Car | 1/17 | 3/17 | 4/27 |
| lo2 | Truck | 0/3 | 1/3 | 0/2 |
| lo2 | Bus | 0/0 | 0/0 | 1/2 |
| lo2 | Cyclist | 0/3 | 5/16 | 4/11 |
| lo2 | Pedestrian | 1/3 | 0/5 | 1/5 |
| lo3 | Car | 4/31 | 6/43 | 23/64 |
| lo3 | Cyclist | 4/9 | 5/15 | 6/14 |
| lo3 | Pedestrian | 0/0 | 1/3 | 2/4 |
| lo4 | Car | 17/28 | 24/51 | 24/56 |
| lo4 | Cyclist | 3/4 | 10/16 | 1/10 |
| lo4 | Pedestrian | 0/0 | 0/2 | 2/3 |
| lo5 | Car | 8/29 | 17/36 | 16/58 |
| lo5 | Cyclist | 3/4 | 9/24 | 6/21 |
| lo5 | Pedestrian | 2/2 | 3/6 | 2/2 |
| lo6 | Car | 29/32 | 32/51 | 32/45 |
| lo6 | Cyclist | 9/9 | 25/31 | 6/19 |
| lo6 | Pedestrian | 0/0 | 2/3 | 2/2 |

## 3. Nguyên nhân gốc và phạm vi kết luận

| Lô | Nhận định gốc | Bằng chứng kiểm local |
| --- | --- | --- |
| lo1 | nhãn: dịch ngang; lỗi model còn lại | Car/Cyclist thật khớp điểm hơn sau dịch; E6 5/8 QC là cây/đối tượng nền |
| lo2 | model: lỗi lẻ, không lỗi hình học cả lô | 5/9 OK, 1 E2 và 3 E8; các xe T4 gần đều có thật |
| lo3 | model: E6/E4 và che khuất | QC có 2 Car nhầm người/xe máy; không đủ chênh peer để đảo yaw |
| lo4 | nhãn: scale Car; model: box ma còn lại | 3 box T4 cùng co; 2 Car thật QC xác minh sau scale; E3 48→1 |
| lo5 | model và sai số ground cục bộ | Cyclist 512 điểm là bụi cây; một cờ E2 trên nền cao bị bác sau xem ảnh |
| lo6 | nhãn: z toàn lô; model còn lại | Hai Car gần xác nhận treo cao; sau dz=-0,5, Car khác khớp thân; E6 trên cột/cây |

Root cause của lỗi hình học đã sửa là giả thuyết `nhãn`; lỗi lẻ còn lại là `model`,
không khẳng định model/cảm biến gây ra mọi cờ. Chưa có dữ liệu chứng minh lỗi cảm biến.

## 4. Đối chiếu ≥2 điểm yếu Day 24

Nguồn trên máy: Day24 `ket-qua/member_report_v1.md`, `decision.md`, các snapshot.
Các số Day24 dưới đây là nội dung hồ sơ đã có, không phải đo Gold mới của Day25.

1. **E2 và cách đo ground:** Day24 E2 nguồn T giảm 5 xuống 1 (0,235→0,048 lỗi/10 box),
   bản v1 có sai số đáy trung bình 0,0512 m trên 191 box. Day25 lo6 Car gap 0,5178 m
   có tính hệ thống khác hẳn lỗi lẻ, nhưng sau sửa vẫn có E2 lẻ do proxy ground/dốc.
2. **E6 box ma và điểm thưa:** Day24 xóa các box hàng rào/dải phân cách, gồm
   s02f10:p11, s05f13:p19, s05f42:p9. Day25 lo1 E6 trước sửa 18/219, giảm rõ
   sau dịch; không suy mọi E6 là box ma vì box bị dịch cũng hụt điểm. TK-4 đã được đối chiếu thêm hai camera local; không dựa riêng vào ngưỡng điểm.
3. **E5 không thể bắt bằng kiểm box có sẵn:** Bus s02f10:m1 ở 18,6 m không có trong
   pre-label Day24. Day25 chưa quét ảnh toàn frame nên không có cơ sở nói E5=0.
4. **Dải xa cần xem riêng:** Day24 QC ghi s05f42:p21 ở 49,54 m chỉ 8 điểm và E7~0,35 m;
   bảng phân tầng Day25 cho phép chọn ưu tiên dải xa, không đánh đồng thưa điểm với vật giả.

## 5. Kết quả kiểm trực quan local

Đã chấm 60 mẫu có AI hỗ trợ xem camera/Top/Side, theo yêu cầu kiểm nhanh xấp xỉ.
T4 31 lượt, gồm một lần xem lại Cyclist lo5 s05f19:p23 bằng hai camera.

| Lô | QC | Chính | Nhẹ | Nặng | E6 | Quyết định |
| --- | --- | --- | --- | --- | --- | --- |
| lo1 | 8 | 6 | 1 | 0 | 5/8 (62.5%) | Release |
| lo2 | 9 | 1 | 3 | 0 | 0/9 (0.0%) | Release |
| lo3 | 11 | 8 | 1 | 0 | 5/11 (45.5%) | Release |
| lo4 | 10 | 6 | 1 | 0 | 5/10 (50.0%) | Release |
| lo5 | 10 | 5 | 1 | 0 | 5/10 (50.0%) | Release |
| lo6 | 12 | 7 | 2 | 0 | 7/12 (58.3%) | Release |

27/60 QC được ghi E6; 5 lô có cùng kiểu nhầm cây/cột/rào thành vật thể. Nhiều box
ma có hàng trăm điểm nên chỉ dùng ngưỡng <5 điểm sẽ bỏ sót. lo5 s05f19:p23 có 512 điểm
nhưng hai camera đều thấy bụi cây. lo3 có 2 E4: Car thực ra là vùng người/xe máy.
Các nhận định trên là sàng lọc trực quan xấp xỉ, không phải nhãn Gold.

Không áp thêm dịch z để chữa box cây. Các phán quyết Release dùng cây README sau khi
đối chiếu lỗi model giữa lô; không nhận dữ liệu hết lỗi. Xem decision.md để biết lý do
khác gợi ý Rework của summary chỉ xét mã lặp trong từng lô.

## 6. Chưa kiểm

Chưa kiểm hết toàn bộ 1.061 box cuối, chưa quét độc lập mọi camera để phát hiện E5,
ground truth T7 được Coach giữ kín để chấm; không có kết quả đối chiếu Gold công khai. Phần tự phản biện đã viết, chưa có phiên chất vấn trực tiếp. Một số mục xa/che khuất còn
độ chắc vừa, đã nêu trong note. Chủ repo cho phép chuyển từ CVAT sang ảnh/LiDAR local;
không nhận đã hoàn thành 6 task hay 60 lượt QC trong giao diện CVAT.
