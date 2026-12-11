# Mốc đối chiếu pre-label Day 24 · T005

P1 · Frame `s02f10` · Nguồn nhãn: Day24 `local/pp_L1.json` và
`ket-qua/snapshots/r2_L1_K2.csv` (bản v1 của học viên, không phải ground truth 6 lô Day25).
Đã kiểm bổ sung trực tiếp **14 bản xem local** camera/Top/Side: p1…p10,
Bus m1, và p18/p26/p28. Theo phương án local được chủ repo yêu cầu, không tạo
job CVAT mới. `local/t1_final.csv` ban đầu được tái dựng từ v1, nay được rà lại
và chấp nhận sau đối chiếu ảnh/điểm; đây không phải export giả từ CVAT.

Kết quả trong 10 box đầu: **9 giữ theo dung sai cost, 1 sửa chính p3**.
p3 có đáy ban đầu -1,518 m, gap≈+0,355 m; chấp nhận z mới -1,0633 m
(từ -0,7085 m, dz=-0,3548 m) sau xem Side và xe van trong cam03.
Các chỉnh nhỏ từ v1 như yaw p1 vẫn dưới dung sai tính công, không đếm thành sửa chính.
**Thêm Bus m1**: cam05 và 2.640 điểm LiDAR xác nhận xe buýt thật ở 18,6 m,
không có box tương ứng trong pre-label. Hình học tham khảo v1 đã được nhìn lại;
đáy Bus≈-1,963 m, sát ground cục bộ. Ảnh xem ở `local/t1_review/`, không commit.

ID công khai `p1…p10` là vị trí 1-based trong frame; `pp_id` trong JSON là thuộc tính riêng.

| So sánh | Giữ | Sửa | Xóa | Thêm | Công sửa |
| --- | ---: | ---: | ---: | ---: | ---: |
| pre → bản local 10 box + Bus đã rà | 27 | 1 | 0 | 1 | 1,5 |
| pre → Day 24 v1 | 19 | 4 | 5 | 1 | 4,5 |
| bản local đã rà → Day 24 v1 | 21 | 3 | 5 | 0 | 3,0 |

Chạy lại bằng `python scripts/prelabel.py cost <trước.csv> <sau.csv> --frame s02f10`
với các cặp file `local/t1_pre.csv`, `local/t1_final.csv`, `local/day24_v1.csv`.
Công sửa = `0,3*xóa + thêm + 0,5*sửa`. Vẽ mới 24 vật chuẩn tốn 24 đơn vị,
đối chiếu pre → v1 tốn 4,5, tiết kiệm `1 - 4,5/24 = 81,25%`.
Không dùng 29 box của bản local còn giữ phần chưa xử lý (còn box ma) làm mẫu số vẽ mới nhãn chuẩn.

`checks.py` Day 24 ghi nhận 16 cờ trên 28 box trong `local/t1_checks_flags.csv`:
`s02f10:p18` có E6/R_EGO_GHOST và E2/R_DAY. Script bỏ sót E5:
Bus `s02f10:m1` có trong v1 nhưng không có trong pre-label, dài 12,42 m, cự ly 18,6 m.

## Ba box có cơ sở tin từ đối chiếu nhãn và xem local

| Box | Class | Score | Số đo / bằng chứng |
| --- | --- | ---: | --- |
| s02f10:p1 | Car | 0,9518 | 11,0 m; lwh 4,23/1,86/1,42 m; giữ ở v1 |
| s02f10:p7 | Car | 0,8794 | 17,5 m; lwh 4,48/1,80/1,47 m; giữ ở v1 |
| s02f10:p8 | Car | 0,8595 | 11,3 m; đáy -1,84 m; giữ ở v1 |

## Ba box cần nghi ngờ

| Box | Class | Score | Số đo / bằng chứng |
| --- | --- | ---: | --- |
| s02f10:p18 | Car | 0,4512 | 0,3 m, gần ego; đã bị xóa khỏi v1 |
| s02f10:p26 | Car | 0,3546 | l=2,64 m, đáy -1,09 m; đã bị xóa khỏi v1 |
| s02f10:p28 | Car | 0,3194 | 42,8 m, đáy -0,11 m; đã bị xóa khỏi v1 |

Tôi ưu tiên tin Car gần, score cao khi đã đối chiếu v1 và xem local; score không thay thế
kiểm camera/Side. Số 81,25% là công so với nhãn Day 24 v1, không phải kết quả Gold
ẩn hay phép đo thời gian thao tác mới. T1 nằm ngoài 6 lô Day 25, dùng 0/40 lượt soi.

T1 hoàn tất theo phương án local: 14 bản xem nằm ngoài 6 lô Day25 nên
không cộng vào 31/40 lượt T4. Chưa có lượt người học kiểm độc lập toàn bộ kết quả AI.
