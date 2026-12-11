# Kết quả tự kiểm · 11/12/2026 · T005

## Kiểm thử code

PowerShell: đặt `$env:PYTHONUTF8='1'`, chạy `.venv/Scripts/python.exe -m pytest -q`.
Kết quả **60 passed**: 57 tests có sẵn và 3 regression mới. Có synthetic regression
cho dịch ngang hai class, co kích thước, mẫu ít/không có ground và biên 50 m.
Tests dùng dữ liệu giả/fake CVAT, không chứng minh chất lượng nhãn thật trên camera.

## Kiểm tra dữ liệu và bằng chứng

- `check_setup.py --data data`: thành công, đọc được gói 6 lô.
- Chạy batch_checks trước/sau sửa: thành công, mỗi report đủ 6 lô và chỉ chứa số hữu hạn.
  Cờ lô trước: lo1 L-XY, lo4 L-SIZE, lo6 L-Z. Sau: lo1 L-Z Cyclist, các lô khác L-NONE.
- Đã kiểm phép biến đổi từng box: lo1 dx=-0,4/dy=+0,35; lo4 Car scale=1/0,85
  giữ đáy; lo6 dz=-0,5. Frame, số box mỗi frame, class, pp_id và metadata được giữ.
- `qc.csv`: 60 ID duy nhất, thuộc file cuối, SHA256 khớp; seed T005 tái lập đúng mẫu.
  Số mẫu lo1…lo6: **8, 9, 11, 10, 10, 12**. Chưa có dòng chấm hợp lệ.
- `review_queue.csv` local: 18 đề xuất pass2, 12 đề xuất pass3 khác box đã chọn
  trong từng lô, 60 tra cứu QC. Chưa mở CVAT, chưa chấm tự động thành OK.
- `audit_report.py`: opened=0, budget_left=40. Các cờ gợi ý nằm trong note của
  pass1/opened=N; không ghi mã lỗi đã xác nhận vào cột code.
- T1: chạy lại 3 cặp cost được 1,5 / 4,5 / 3,0. Bản sửa 10 box là tái dựng snapshot
  Day24, chưa phải job export từ lượt thao tác T1 mới.
- PDF đã render và kiểm bằng mắt đủ 5 trang, văn bản nằm trong khổ trang, không
  có ảnh nhúng. Các liên kết nội bộ báo cáo tồn tại.
- `git diff --cached --check` đạt; `tracked_leaks()` không phát hiện file cấm.
  Data, local, guide, mật khẩu, LiDAR và ảnh không được stage.

## Checkpoint cấu trúc

| Mốc | Kết quả | Giới hạn |
| --- | --- | --- |
| plan | Đạt | Không xác nhận thời gian push GitHub |
| script | Đạt | Script chỉ sàng lọc, chưa xác nhận lỗi thật |
| audit | Đạt cấu trúc | Không có lượt mở trực quan; T4 chưa hoàn tất |
| lock | Chưa đạt | 60 dòng QC chưa chấm; 0/60 đã kiểm và thiếu hạn ngạch mỗi lô |
| submit | Chưa đạt | Chưa có lock-d25; các điều kiện T4/QC/T7 vẫn chưa hoàn tất |

## CVAT và phần phụ thuộc người kiểm

Kiểm ngoài sandbox xác nhận container CVAT đang chạy và API báo **2.82.1**.
`check_setup.py --data data --cvat-url http://localhost:8080` chưa đạt vì code hiện
yêu cầu **≥2.83 trong nhánh 2.x**. Hướng dẫn local nói chỉ đổi SDK sang 2.82 là chưa đủ
với guard hiện tại. Chưa nâng server hoặc hạ guard.

Chủ repo xác nhận chưa kiểm T4/QC và chưa có đáp án T7. Vì vậy toàn bộ phán quyết
đang Hold/root_cause=quy trình. Không bịa số lỗi chính/nặng bằng 0, không nhận đã
phản biện hoặc đã thay quyết định sau xem box, không đặt tag lock-d25/submit-d25.
Việc còn lại được ghi trong [remaining_work.md](remaining_work.md).

Theo yêu cầu chủ repo: chỉ commit trên máy, không push và không nộp LMS.
