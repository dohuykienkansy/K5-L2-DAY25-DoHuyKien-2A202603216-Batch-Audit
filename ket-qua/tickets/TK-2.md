# TK-2 · Car bị co kích thước

- **Mã:** TK-2
- **Batch:** lo4
- **Mức:** chinh
- **Trạng thái:** mở
- **Kiểu:** L-SIZE
- **Hiện tượng:** 135 Car: median l/w/h 3,5398/1,4863/1,2741 m, 0/135 trong bảng, 48/135 cờ E3; 3/3 box T4 co cùng hướng.
- **Bằng chứng:** batch_report.json; audit_log.csv dòng 35, 36; qc.csv có hai box xác minh, và fix_log.csv.
- **Ví dụ:** s04f07:p6, s04f27:p7, s05f09:p23; Car QC s03f52:p12 và s04f27:p5 xác minh sau scale.
- **Tác động:** Car bị cắt phần thân/nóc, sai không gian chiếm chỗ; không thay class khác.
- **Đề nghị:** Kiểm hệ số scale trong chuỗi xuất nhãn và quy ước giữ đáy khi đổi chiều cao.
- **Đã làm:** Giữ scale 1/0,85 cho l/w/h, keep_base=true; E3 48→1, trong bảng 0→87/135. Box ma còn lại không được coi là size đã sửa hỏng.

Phương pháp: AI hỗ trợ xem camera/Top/Side local; kiểm nhanh xấp xỉ theo yêu cầu
chủ repo. Không đính kèm ảnh VF vào Git; không gọi đây là kết luận Gold của Coach.
