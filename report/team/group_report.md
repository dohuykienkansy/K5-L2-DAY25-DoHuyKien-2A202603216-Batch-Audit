# Báo cáo LAB DAY25 · T005 · K5-L2

Làm cá nhân: Đỗ Huy Kiên, MSSV 202603216 (mã repo 2A202603216), vai P1.
Phân công: [TEAM.md](../../TEAM.md); bằng chứng: [ket-qua](../../ket-qua/).
**Bản hiện tại hoàn tất phần tính toán, còn chờ kiểm trực quan và đáp án Coach.**

## Kết quả có thể tái lập

36 frame, 1.060 box ≤50 m trước sửa; batch_checks phát hiện 3 ứng viên lo1 L-XY,
lo4 L-SIZE, lo6 L-Z. Số cờ box 516→397 (một box có thể mang nhiều cờ).
T1 đối chiếu nhãn Day24 s02f10: công pre→v1=4,5 trên 24 vật chuẩn, tiết kiệm 81,25%.
Bản sửa 10 box T1 được tái dựng từ snapshot, không phải job CVAT mới.

| Lô | Giả thuyết | Phép thử giữ trong file | Cờ sau | QC đã chấm/rút | Ban đầu / hiện tại |
| --- | --- | --- | --- | --- | --- |
| lo1 | L-XY | -0.4;0.35 | L-Z | 0/8 | Hold / Hold |
| lo2 | L-NONE | không sửa | L-NONE | 0/9 | Hold / Hold |
| lo3 | L-NONE | không sửa | L-NONE | 0/11 | Hold / Hold |
| lo4 | L-SIZE | 1.1764705882352942;1.1764705882352942;1.1764705882352942;true | L-NONE | 0/10 | Hold / Hold |
| lo5 | L-NONE | không sửa | L-NONE | 0/10 | Hold / Hold |
| lo6 | L-Z | -0.5 | L-NONE | 0/12 | Hold / Hold |

File sửa có đầy đủ frame và giữ metadata; không tạo fixed cho lo2/lo3/lo5.
lo1 có 220 thay vì 219 box đủ bán kính sau dịch, do một box qua biên 50 m.
Số box trong file không tăng. lo4 E3 48→1 trên 135 Car; lo6 Car gap 0,5178→0,0178 m.
lo1 còn L-Z Cyclist sau sửa; không tuyên bố mọi lỗi đã hết hoặc tiếp tục sửa z theo proxy.

## Ngân sách và QC

Kế hoạch đã commit ở fe13b83, ngân sách 40. Nhật ký hiện có 18 đề xuất pass1,
opened=N; chưa có lượt mở T4 thực tế. Bảng local/review_queue.csv chuẩn bị 18 box
pass2 và 12 box pass3 độc lập (30 lượt dự kiến, còn 10 dự phòng).
Đã rút 60 QC seed T005 có SHA256 file cuối, nhưng chưa chấm. Giữ tất cả Hold
vì thiếu bằng chứng kiểm, root_cause=quy trình. Không báo lỗi chính/nặng=0.

## Giới hạn, phản biện và điều bỏ sót

Chưa có T7/phiên chất vấn, không nhận đã nghe đáp án hoặc đổi quyết định sau mở box.
Điều dễ bỏ sót: E5 không có box, E1 đảo 180°, E4/E8 và địa hình làm ground proxy sai.
Một câu chất vấn có thể trả lời ngay: vì sao không sửa yaw lo3 dù 7/17=41,18%?
Vì chênh median đối chứng chỉ khoảng 18,3 điểm %, dưới ngưỡng 20 và chưa có camera.
Chưa kiểm: chất vấn về mức giảm công sửa theo Gold, nguyên nhân thật của L-Z còn lại
ở lo1 và tỷ lệ lỗi thật QC. Chưa tạo verdict_revised.json, lock-d25 hay submit-d25.

## Tái chạy và bàn giao

Xem [hướng dẫn chạy](../../src/README.md) và [việc còn lại](../../ket-qua/remaining_work.md).
PDF 5 trang chỉ chứa số liệu/bảng, ghi rõ trạng thái chờ. Không đưa ảnh VF/CVAT,
dữ liệu gốc, mật khẩu hay guide local vào Git. Chỉ commit local, không push.
