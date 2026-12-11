# Báo cáo tín hiệu lỗi model · T005 · P1

## 1. Tóm tắt

36 frame, 1.060 box ≤50 m trước sửa. Script sinh 516 cờ E2/E3/E6 (một box có thể
nhiều cờ); sau ba phép thử còn 397 cờ. Đây là số cảnh báo, **không phải số lỗi thật**.
Ba giả thuyết nổi bật: lo1 dịch ngang, lo4 Car co kích thước, lo6 lệch z.
Không đổ lỗi model cho các biến đổi đồng loạt trước khi Coach công bố.
Các bản sửa đều đang chờ xác minh trực quan; lo1 còn tín hiệu L-Z Cyclist sau sửa.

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

| Lô | Giả thuyết nguyên nhân | Bằng chứng / điều chưa biết |
| --- | --- | --- |
| lo1 | nhãn/quy trình: dịch cùng vector | Hai class tăng hỗ trợ điểm; chưa biết biến đổi Coach |
| lo2 | model hoặc đa dạng vật thể thật | 8/30 Cyclist cờ E3, chỉ 2 Bus; chưa kiểm class/camera |
| lo3 | hướng giao thông hoặc model yaw | 7/17 cặp trái hướng; chưa xem camera để phân xử |
| lo4 | nhãn/quy trình: scale đồng loạt | 135 Car, E3 48→1; không sửa Cyclist |
| lo5 | model/ground proxy, mẫu ít | Pedestrian 7/10 E2; chưa phân biệt dốc với đáy sai |
| lo6 | nhãn/quy trình: z toàn lô | dz=-0,5 đưa gap Car 0,518→0,018 m |

Root cause trong diagnosis hiện là `quy trình` vì chưa hoàn tất bằng chứng T4/QC,
không khẳng định model/cảm biến gây ra mọi cờ. Chưa có dữ liệu chứng minh lỗi cảm biến.

## 4. Đối chiếu ≥2 điểm yếu Day 24

Nguồn trên máy: Day24 `ket-qua/member_report_v1.md`, `decision.md`, các snapshot.
Các số Day24 dưới đây là nội dung hồ sơ đã có, không phải đo Gold mới của Day25.

1. **E2 và cách đo ground:** Day24 E2 nguồn T giảm 5 xuống 1 (0,235→0,048 lỗi/10 box),
   bản v1 có sai số đáy trung bình 0,0512 m trên 191 box. Day25 lo6 Car gap 0,5178 m
   có tính hệ thống khác hẳn lỗi lẻ, nhưng sau sửa vẫn có E2 lẻ do proxy ground/dốc.
2. **E6 box ma và điểm thưa:** Day24 xóa các box hàng rào/dải phân cách, gồm
   s02f10:p11, s05f13:p19, s05f42:p9. Day25 lo1 E6 trước sửa 18/219, giảm rõ
   sau dịch; không suy mọi E6 là box ma vì box bị dịch cũng hụt điểm. TK-4 chỉ là ứng viên.
3. **E5 không thể bắt bằng kiểm box có sẵn:** Bus s02f10:m1 ở 18,6 m không có trong
   pre-label Day24. Day25 chưa quét ảnh toàn frame nên không có cơ sở nói E5=0.
4. **Dải xa cần xem riêng:** Day24 QC ghi s05f42:p21 ở 49,54 m chỉ 8 điểm và E7~0,35 m;
   bảng phân tầng Day25 cho phép chọn ưu tiên dải xa, không đánh đồng thưa điểm với vật giả.

## 5. Chưa xem

Chưa mở Top/Side/camera của 6 lô, chưa chấm 60 QC, chưa đối chiếu đáp án T7 và
chưa phản biện thực tế. E1/E4/E5/E8, class Bus/Truck ít mẫu, dải xa và L-Z còn lại
ở lo1 phải được kiểm tiếp. Không báo precision, recall, % lỗi thật hoặc mức cải thiện
công sửa 6 lô khi chưa có nhãn chuẩn.
