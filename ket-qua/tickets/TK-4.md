# TK-4 · Ứng viên E6 đơn lẻ ở lô không cờ cả lô

- **Mã:** TK-4
- **Batch:** lo5
- **Mức:** chinh (ưu tiên kiểm, chưa phân xử lỗi thật)
- **Trạng thái:** mở
- **Kiểu:** E6
- **Hiện tượng:** s02f33:p2 có 1 điểm trong hộp (<5),
  cự ly 18.03 m, cần phân biệt box ma với khuất/thưa điểm.
- **Bằng chứng:** flags.csv, rule_points; lo5 không cảnh báo cả lô ở cả trước/sau sửa.
  Chưa có dòng opened=Y, chưa xem camera, không gọi đây là E6 đã xác nhận.
- **Ví dụ:** s02f33:p2, Car,
  xyz=(17.9927,-1.1949,-0.6653), đáy -1.4105 m.
- **Tác động:** Một ứng viên được nêu; lo5 Car có 10/123 cờ E6 tự động,
  chưa biết bao nhiêu box ma thật. Không suy rộng thành L-OTHER toàn lô.
- **Đề nghị:** P1 mở camera + Top/Side để phân biệt xe thật, che khuất và hàng rào;
  chỉ xóa nếu không có vật thật; gửi đội model phân tích khi đã phân xử.
- **Đã làm:** Ghi phiếu ứng viên, không xóa box, không sửa lô sạch theo script.
