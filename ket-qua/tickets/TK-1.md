# TK-1 · Dịch ngang đồng hướng

- **Mã:** TK-1
- **Batch:** lo1
- **Mức:** chinh
- **Trạng thái:** mở
- **Kiểu:** L-XY
- **Hiện tượng:** Car/Cyclist có cùng hướng lệch; overlay sau dx=-0,4/dy=+0,35 m ôm cụm thân tốt hơn, Car points 25086→36310.
- **Bằng chứng:** batch_report.json và bản sau; audit_log.csv dòng 20 và 21 (header=1), opened=Y, scope local.
- **Ví dụ:** s01f59:p15 Car; s03f49:p7 Cyclist; xác minh Car khác s03f49:p1 và QC s04f15:p5.
- **Tác động:** 220 box của 6 frame được dịch; không thêm/xóa box. Sau dịch có một box qua biên 50 m.
- **Đề nghị:** Kiểm đường chuyển đổi tọa độ nhãn, giữ điểm LiDAR/camera làm đối chứng, không sửa z theo box cây.
- **Đã làm:** Giữ lo1_fixed.json; các E6/E2 lẻ được ghi riêng, cờ L-Z Cyclist chưa được coi là lỗi z toàn class.

Phương pháp: AI hỗ trợ xem camera/Top/Side local; kiểm nhanh xấp xỉ theo yêu cầu
chủ repo. Không đính kèm ảnh VF vào Git; không gọi đây là kết luận Gold của Coach.
