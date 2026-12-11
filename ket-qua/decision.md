# Quyết định dự thảo cho 6 lô · T005 · P1

Seed QC: `random.seed("T005")` · lệnh: `python scripts/qc_sample.py draw data --group T005 --fixed ket-qua --out ket-qua/qc.csv` · số box: 60

**Trạng thái: chưa khóa.** 60 box đã được rút mẫu đúng file cuối và SHA256,
nhưng 0 box đã chấm. `Hold` là quyết định tạm giữ vì chưa đủ bằng chứng kiểm,
không có nghĩa cả 6 lô bị cài lỗi. `L-NONE` chỉ là không có cảnh báo tự động đủ ngưỡng.
Không ghi `qc_shortfall`: mọi lô đều có ≥8 box vật lý, thiếu ở đây là lượt kiểm thực tế.

| Lô | Quyết định | Giả thuyết gốc | Cờ sau sửa | QC đã chấm/đã rút | Nguyên nhân Hold |
| --- | --- | --- | --- | --- | --- |
| lo1 | Hold | L-XY | L-Z | 0/8 | quy trình |
| lo2 | Hold | L-NONE | L-NONE | 0/9 | quy trình |
| lo3 | Hold | L-NONE | L-NONE | 0/11 | quy trình |
| lo4 | Hold | L-SIZE | L-NONE | 0/10 | quy trình |
| lo5 | Hold | L-NONE | L-NONE | 0/10 | quy trình |
| lo6 | Hold | L-Z | L-NONE | 0/12 | quy trình |

Số lỗi chính/nặng thực tế trong mẫu: **chưa biết**, không ghi 0.
File cuối: lo1_fixed.json, lo4_fixed.json, lo6_fixed.json; lo2/lo3/lo5 dùng nhãn gốc.
Các bản sửa là phép thử số và còn có thể phải hoàn tác sau CVAT. lo1 tăng từ 219 lên
220 box đủ bán kính vì một Car qua biên 50 m; không thêm box mới.

Áp dụng cây quyết định README sau khi T4/QC hoàn tất: bằng chứng mơ hồ → Hold;
phép sửa tệ hơn → hoàn tác; một mã chính/nặng lặp >30% mẫu và khác lô đối chứng →
Rework; hết lỗi cả lô và đủ QC → Release. Cờ E2/E3/E6 tự động không thay mã chấm tay.
Không đổi quyết định dựa riêng vào việc script hết cờ. lo1 còn L-Z Cyclist sau sửa
cần Side/camera; chưa kết luận hỏng còn lại hoặc lỗi ground.

Chưa có phiên phản biện/T7, chưa tạo verdict_revised.json. Không đặt lock-d25 hay
submit-d25 trước khi QC hợp lệ và hồ sơ hoàn tất. Không push theo yêu cầu chủ repo.
