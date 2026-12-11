# Trạng thái bàn giao DAY25 · T005

## T4/QC đã hoàn tất theo phương án local được yêu cầu

- Đã kiểm camera/Top/Side local có AI hỗ trợ: 31 lượt T4, 60/60 mẫu QC hợp lệ,
  seed T005, ≥8/lô, đúng SHA256. Kết quả là kiểm nhanh xấp xỉ, chưa có Gold.
- Giữ 3 file sửa lo1/lo4/lo6; chẩn đoán và quyết định được cập nhật từ bằng chứng.
- 252 ảnh camera đã vẽ nhãn tại local/annotated/index.html; 90 card xem tại
  local/review_sheets. Ảnh gốc trong data/ không đổi, toàn bộ ảnh giữ ngoài Git.
- CVAT đã tạo task lo1 #33/job #33. Chủ repo yêu cầu ngừng tải lên Chrome và dùng
  dữ liệu sẵn trên máy, nên không tạo nốt 5 task gốc/3 task fixed. Không nhận là
  đã kiểm các lượt trên giao diện CVAT. Chênh phiên bản 2.82.1 / yêu cầu ≥2.83
  của check_setup vẫn tồn tại, không cần nâng server để chạy phương án local.

## Phần còn phụ thuộc Coach hoặc đối soát độc lập

1. Chưa có đáp án T7 hoặc phiên phản biện thực tế; sau khi có, cập nhật điều bỏ sót
   và dùng verdict_revised.json nếu đổi phán quyết sau một mốc khóa hợp lệ.
2. Người học có thể đối soát các ca xa/che khuất trong note khi có thêm thời gian.
   Không có Gold nên chưa báo công sửa chuẩn còn lại hoặc precision/recall 6 lô.
3. T1 dùng đối chiếu snapshot Day24, chưa phải job export từ thao tác T1 mới.
4. Theo chỉ dẫn **chỉ commit**, không tự push, tạo tag lock-d25/submit-d25 hay nộp LMS.
   Mốc submit của labkit vẫn yêu cầu tag lock-d25 theo quy trình lớp. Khi chủ repo
   muốn thực hiện mốc đó, làm theo SUBMISSION.md; không backdate thời gian push.
