# TK-4 · Cyclist trên bụi cây dù nhiều điểm

- **Mã:** TK-4
- **Batch:** lo5
- **Mức:** chinh
- **Trạng thái:** mở
- **Kiểu:** E6
- **Hiện tượng:** Cyclist s05f19:p23 ở 4,46 m có 512 điểm, nhưng tâm chiếu ở cả cam01/cam06 nằm trong bụi cây, không có người/xe đạp.
- **Bằng chứng:** audit_log.csv dòng 41 và dòng mở lại cuối log; local/review_sheets/review-60-alternate.jpg giữ local, không commit ảnh.
- **Ví dụ:** s05f19:p23, Cyclist; xem thêm s01f18:p13 cùng kiểu box cây.
- **Tác động:** Phép kiểm thưa điểm bỏ sót; lo5 QC có 5/10 E6. Đây là lỗi lẻ model tái diễn nhiều lô, không thành L-OTHER riêng lo5.
- **Đề nghị:** Bổ sung negative mining cây/cột/rào, kết hợp ảnh camera và phân bố chiều cao thay vì chỉ ngưỡng số điểm.
- **Đã làm:** Xác minh thêm hai camera, tính thêm 1 lượt T4; giữ lỗi lẻ trong ticket/QC, không sửa cả lô sạch hoặc xóa hàng loạt theo thống kê.

Phương pháp: AI hỗ trợ xem camera/Top/Side local; kiểm nhanh xấp xỉ theo yêu cầu
chủ repo. Không đính kèm ảnh VF vào Git; không gọi đây là kết luận Gold của Coach.
