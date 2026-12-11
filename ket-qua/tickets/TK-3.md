# TK-3 · Cả lô nâng cao

- **Mã:** TK-3
- **Batch:** lo6
- **Mức:** chinh
- **Trạng thái:** mở
- **Kiểu:** L-Z
- **Hiện tượng:** Hai Car gần có gap +0,634/+0,567 m; median gap Car +0,5178 m trước sửa.
- **Bằng chứng:** audit_log.csv dòng 45, 46; batch_report trước/sau và fix_log.csv.
- **Ví dụ:** s05f41:p1, s05f41:p7 trước sửa; s01f56:p17, s01f56:p7 sau sửa.
- **Tác động:** 192 box trong 6 frame được thử hạ; trước sửa hộp treo cao cắt phần dưới thân xe.
- **Đề nghị:** Kiểm offset z tại bước chuyển nhãn; không quy cho cảm biến khi chưa có bằng chứng hiệu chuẩn sai.
- **Đã làm:** Giữ dz=-0,5 m; median gap Car 0,5178→0,0178 m và base -1,2297→-1,7297 m; xác minh hai box khác qua camera/Side local.

Phương pháp: AI hỗ trợ xem camera/Top/Side local; kiểm nhanh xấp xỉ theo yêu cầu
chủ repo. Không đính kèm ảnh VF vào Git; không gọi đây là kết luận Gold của Coach.
