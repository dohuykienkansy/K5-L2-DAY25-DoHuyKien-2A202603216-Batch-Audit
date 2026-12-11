# TK-1 · Dịch ngang đồng hướng trên hai class

- **Mã:** TK-1
- **Batch:** lo1
- **Mức:** chinh (ưu tiên kiểm, chưa chấm mức lỗi trực quan)
- **Trạng thái:** mở
- **Kiểu:** L-XY
- **Hiện tượng:** Car/Cyclist tối ưu vector (-0,35;+0,30)/(-0,40;+0,35) m; hỗ trợ điểm tăng 1,447×/1,730×.
- **Bằng chứng:** batch_report.json → lo1.evidence.statistics, batch_report_sau_sua.json;
  audit_log.csv dòng 2 (tính header=1) chỉ pass1/opened=N, không phải lượt xem camera.
- **Ví dụ:** s01f59:p15, Car,
  6.23 m, 1198 điểm, đáy -1.5631 m. Chưa mở CVAT.
- **Tác động:** 220 box được thử dịch dx=-0,4, dy=+0,35; không xóa/thêm. Sau sửa còn tín hiệu L-Z Cyclist.
- **Đề nghị:** Kiểm ≥2/3 box trên Top/Side/camera, rồi xác nhận hoặc hoàn tác dịch; không hạ z theo cờ phụ.
- **Đã làm:** 220 box được thử dịch dx=-0,4, dy=+0,35; không xóa/thêm. Sau sửa còn tín hiệu L-Z Cyclist. Đo bằng script, chưa có xác nhận Coach/T7.
