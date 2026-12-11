# TK-5 · Car nhầm vùng người và xe máy

- **Mã:** TK-5
- **Batch:** lo3
- **Mức:** chinh
- **Trạng thái:** mở
- **Kiểu:** E4
- **Hiện tượng:** Hai mẫu QC mang nhãn Car có ảnh người/xe máy trong vùng chiếu, không phải thân ô tô.
- **Bằng chứng:** qc.csv hai dòng định danh trên, note từ camera cam08 và Top/Side; batch rule size không phát hiện được bản chất class.
- **Ví dụ:** s05f12:p29 Car ở 38,01 m; s05f24:p6 Car ở 32,24 m.
- **Tác động:** 2/11 QC lo3 là E4; không thể khắc phục bằng một phép yaw hay scale cho cả Car.
- **Đề nghị:** Đội model xem lại confusion Car/Cyclist và các trường hợp nhiều xe đạp/xe máy đỗ cạnh nhau.
- **Đã làm:** Ghi lỗi và phiếu riêng, không đảo yaw cả Cyclist chỉ vì tỷ lệ đối hướng 7/17.

Phương pháp: AI hỗ trợ xem camera/Top/Side local; kiểm nhanh xấp xỉ theo yêu cầu
chủ repo. Không đính kèm ảnh VF vào Git; không gọi đây là kết luận Gold của Coach.
