# Kết quả tự kiểm sau T4/QC local · 11/12/2026 · T005

## Kiểm thử code

PowerShell: đặt PYTHONUTF8=1, chạy `.venv/Scripts/python.exe -m pytest -q`.
Kết quả **64 passed**: 57 tests có sẵn, 3 regression batch và 4 test phép chiếu/
quy trình nhập nhận xét trực quan. Tests mới kiểm inverse camera pose, intrinsics,
yaw 90°, giữ identity/hash QC và từ chối tự tạo OK khi thiếu nhận xét.
Tests dùng dữ liệu giả, không thay thế Gold.

## T4 và QC thực hiện

- Theo yêu cầu trực tiếp của chủ repo, chuyển sang ảnh/LiDAR local, kiểm nhanh
  xấp xỉ có AI hỗ trợ quan sát. Không nhận đây là 60 lượt chấm trong CVAT hay
  lượt người học tự đối soát độc lập toàn bộ nhận định AI.
- 90 card có camera + Top + Side đã được xem. Một card T4 mở lại thêm hai camera:
  lo5 s05f19:p23, Cyclist 512 điểm thực ra là bụi cây.
- T4: **31/40 lượt**, còn **9**. Phân theo lo1…lo6: **5,5,5,5,6,5**.
  Giữ 18 dòng pass1/opened=N; thêm 18 pass2, 12 pass3 và 1 lần mở lại.
  7 ví dụ lỗi hình học gốc được ghi fixed=Y sau so overlay; lỗi còn lại ghi N.
- QC: **60/60 mẫu**, **8,9,11,10,10,12** theo lô; không trùng, đúng ID/class/hash
  file cuối, seed T005. Reviewer/code/level/note đầy đủ từ nhận xét đã xem.
- Chấm nhanh: **18 OK, 33 chính, 9 nhẹ, 0 nặng**. Đây là nhận định xấp xỉ,
  không phải tỷ lệ lỗi thật toàn quần thể. Các ca xa/che khuất có note riêng.
- E6 theo lô: **5/8,0/9,5/11,5/10,5/10,7/12**. Summary một lô gợi ý Rework
  cho 5 lô; decision.md dùng bước so sánh liên lô của README để giữ Release
  vì cùng lỗi model trên cây/cột/rào, không suy thành lỗi L-* riêng một lô.

## Bằng chứng và artifact

- Ba phép sửa giữ nguyên frame/số box/pp_id/metadata, đã kiểm bằng số và ảnh local:
  lo1 dx=-0,4/dy=+0,35; lo4 Car scale=1/0,85 giữ đáy; lo6 dz=-0,5.
- Report đủ 6 lô. Trước: lo1 L-XY, lo4 L-SIZE, lo6 L-Z.
  Sau: lo1 còn L-Z Cyclist, được phân xử theo các nhãn cây trong mẫu QC;
  không hạ z thêm để ép hết cờ. lo4/lo6 hết cờ hình học cả lô.
- 252 ảnh camera đã vẽ phép chiếu nhãn cuối tại **local/annotated/index.html**,
  90 card tại local/review_sheets. Ảnh gốc không đổi. Các ảnh này bị Git bỏ qua.
- PDF đã render và kiểm bằng mắt đủ 5 trang, văn bản trong khổ trang,
  không ảnh VF/CVAT/BEV. 5 phiếu lỗi dẫn đúng frame/box và dòng nhật ký.
- T1 từ snapshot Day24 vẫn tái lập 3 mức công 1,5 / 4,5 / 3,0; không gọi bản
  tái dựng 10 box là export từ lượt thao tác T1 mới.

## Checkpoint và phần còn lại

**plan/script/audit/lock: đạt** sau khi kiểm cấu trúc và QC trên đúng bộ file
đã stage; không còn thiếu lượt QC. submit vẫn cần tag lock-d25 theo
quy trình lớp. Theo chỉ dẫn **chỉ commit**, không tự tạo tag, không push,
không nộp LMS và không backdate thời gian.

CVAT đã tạo task lo1 #33/job #33. Chủ repo yêu cầu dùng ảnh/LiDAR trên máy nên
không tạo nốt các task bằng Chrome. Server vẫn 2.82.1, dưới guard ≥2.83 của
check_setup; không sửa guard hoặc nâng server chỉ để báo setup pass.
check_setup.py --data data đọc được dữ liệu và không phụ thuộc CVAT.

Chưa có đáp án Coach T7/phiên phản biện hoặc công sửa chuẩn theo Gold 6 lô.
Không tạo verdict_revised.json giả; xem [trạng thái bàn giao](remaining_work.md).
