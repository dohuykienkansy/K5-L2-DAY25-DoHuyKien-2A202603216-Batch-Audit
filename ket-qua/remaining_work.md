# Hồ sơ DAY25 và bước bàn giao · T005

## Nội dung đã xử lý trước khóa

- T1 đã rà local 14 bản xem camera/Top/Side: 10 box đầu, Bus m1 và 3 ca nghi ngờ
  trên frame Day24 s02f10. Chấp nhận bản local sau rà, công 1,5 / 4,5 / 3,0;
  0 lượt của ngân sách 6 lô. Không gọi đây là export từ CVAT.
- T4 dùng 31/40 lượt; QC đủ 60/60, seed T005, ≥8/lô, đúng hash file cuối.
- Giữ 3 file sửa lo1/lo4/lo6; 5 phiếu lỗi, số liệu model và quyết định có bằng chứng.
- 252 ảnh đã vẽ nhãn ở local/annotated/index.html, 90 card T4/QC và 14 card T1
  giữ local; ảnh gốc không đổi, ảnh không đưa vào Git.
- T7: theo phản hồi Coach do học viên cung cấp, ground truth là dữ liệu riêng
  phục vụ chấm điểm, không công bố. Đã khép việc chờ đáp án; không tự đặt mã lỗi
  của Coach, không đọc dữ liệu chấm kín và không bịa precision/recall/công sửa Gold.

## Mốc khóa và mốc nộp

Chuẩn bị lock-d25 sau kiểm cấu trúc T1–T6. Sau khóa chỉ hoàn thiện PDF và hai báo cáo
trong report/team, theo whitelist SUBMISSION.md. Phần tự phản biện T8 được viết
bằng số liệu hiện có, ghi rõ không phải biên bản một phiên chất vấn trực tiếp.
Chỉ tạo verdict_revised.json nếu thực sự đổi quyết định sau khóa; hiện giữ nguyên.
Kết quả kiểm submit và hai mã commit/tag được ghi trong báo cáo nhóm cuối.

## Người học thực hiện

Sau khi soát hồ sơ cuối, tự push trong thư mục repo:

```powershell
git push --atomic origin main refs/tags/lock-d25 refs/tags/submit-d25
```

Agent chỉ chuẩn bị commit/tag local, không tự push hoặc nộp LMS. Sau push thành công,
người học nộp URL fork public theo SUBMISSION.md. Không backdate commit/tag/push hoặc
nhận đã đạt hạn trên lớp khi không có bằng chứng thời gian push.

## Giới hạn phương pháp đã công khai

T1/T4/QC dùng AI hỗ trợ xem local theo yêu cầu kiểm nhanh xấp xỉ của chủ repo;
người học chưa đối soát độc lập mọi nhận định. Chưa quét hết E5 trên toàn quần thể.
CVAT mới có task lo1 #33/job #33; phương án local thay phần tải thêm lên Chrome.
Server 2.82.1 vẫn thấp hơn guard ≥2.83 của check_setup; không đổi guard hoặc nâng
server để ép pass setup. Những khác biệt này không được che thành đã thao tác đủ CVAT.
