# Báo cáo LAB DAY25 · T005 · K5-L2

Đỗ Huy Kiên · 202603216 / 2A202603216 · làm cá nhân · vai P1.
[TEAM](../../TEAM.md) · [bằng chứng](../../ket-qua/) · [cách chạy](../../src/README.md).

## Kết quả

T4/QC đã kiểm nhanh trên dữ liệu local theo yêu cầu chủ repo, có AI hỗ trợ quan sát
camera/Top/Side. Không nhận 60 lượt này được thao tác trong CVAT. CVAT mới có task gốc
lo1 #33/job #33; đã dừng tạo các task tiếp theo khi chủ repo yêu cầu dùng ảnh sẵn trên máy.

36 frame, 1.060 box ≤50 m trước sửa, 1.061 sau sửa do một Car lo1 qua biên 50 m.
Không thêm/xóa box. Ba chẩn đoán: lo1 L-XY, lo4 L-SIZE Car, lo6 L-Z.
lo2/lo3/lo5 L-NONE theo nghĩa không có lỗi hình học riêng cả lô đủ bằng chứng.
Ba file sửa giữ dx/dy=(-0,4;+0,35), scale=1/0,85 giữ đáy, dz=-0,5 m.
E3 lo4 48→1; gap Car lo6 0,5178→0,0178 m; Car points lo1 25086→36310.

## Ngân sách và QC

31/40 lượt T4: 18 pass2 + 12 pass3 + 1 xem lại card 60 bằng hai camera. Còn 9.
Đã chấm 60/60 mẫu đúng seed T005 và SHA256 file cuối; không trùng, ≥8/lô.
Các con số là nhận định trực quan xấp xỉ phục vụ sàng lọc, chưa có Gold/đối soát độc lập.

| Lô | QC | Chính | Nhẹ | Nặng | E6 | Quyết định |
| --- | --- | --- | --- | --- | --- | --- |
| lo1 | 8 | 6 | 1 | 0 | 5/8 (62.5%) | Release |
| lo2 | 9 | 1 | 3 | 0 | 0/9 (0.0%) | Release |
| lo3 | 11 | 8 | 1 | 0 | 5/11 (45.5%) | Release |
| lo4 | 10 | 6 | 1 | 0 | 5/10 (50.0%) | Release |
| lo5 | 10 | 5 | 1 | 0 | 5/10 (50.0%) | Release |
| lo6 | 12 | 7 | 2 | 0 | 7/12 (58.3%) | Release |

Summary một lô gợi ý Rework cho 5 lô vì E6>30%. Quyết định Release theo bước
so sánh liên lô của README: E6 tái diễn ở 5 lô trong khoảng 45,5–62,5%, không phải
một phép dịch/scale/yaw riêng. Lỗi model được ghi trong TK-4/TK-5 và qc.csv.
lo1 còn cờ L-Z Cyclist sau sửa, nhưng mẫu Cyclist nằm trên cây/đối tượng nền;
không sửa thêm z để làm đẹp thống kê. Xem decision.md để biết đầy đủ phạm vi Release.

## T1, điều bỏ sót và phản biện

T1 từ snapshot Day24 s02f10: pre→v1 công 4,5 trên 24 vật chuẩn, tiết kiệm 81,25%.
Bản sửa 10 box được tái dựng từ nhãn v1, không gọi là job export mới.
Điều bỏ sót: box cây có thể chứa 512 điểm nên E6 không đồng nghĩa ít điểm;
Car/Cyclist sai class không được sửa bằng yaw. Một cờ E2 trên nền vỉa hè cao có thể
báo nhầm. Quyết định bản nháp Hold đã chuyển Release sau kiểm local, trước khi khóa.

Chưa có đáp án Coach T7 hoặc phiên chất vấn; không dựng câu trả lời hay đổi quyết định
sau phản biện giả. Chưa biết công sửa chuẩn của 6 lô hoặc E5 trên mọi frame.
Ảnh gán nhãn 252 camera ở local/annotated/index.html, không nằm trong Git.
Chỉ commit local theo yêu cầu, không push hay tự tạo tag khóa/nộp.
