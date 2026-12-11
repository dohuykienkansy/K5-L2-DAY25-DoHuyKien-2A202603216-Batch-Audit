# TK-2 · Car co kích thước đồng loạt

- **Mã:** TK-2
- **Batch:** lo4
- **Mức:** chinh (ưu tiên kiểm, chưa chấm mức lỗi trực quan)
- **Trạng thái:** mở
- **Kiểu:** L-SIZE
- **Hiện tượng:** Median Car 3,5398/1,4863/1,2741 m; 0/135 trong Bảng 4.3 và 48/135 cờ E3.
- **Bằng chứng:** batch_report.json → lo4.evidence.statistics, batch_report_sau_sua.json;
  audit_log.csv dòng 11 (tính header=1) chỉ pass1/opened=N, không phải lượt xem camera.
- **Ví dụ:** s04f07:p6, Car,
  5.03 m, 2424 điểm, đáy -1.4393 m. Chưa mở CVAT.
- **Tác động:** Thử scale 1/0,85 cho 135 Car, giữ đáy; E3 xuống 1/135, chưa kiểm trực quan.
- **Đề nghị:** Kiểm Side để giữ đáy; đối chiếu ≥2 box khác sau sửa và xác nhận hệ số trước khi khóa.
- **Đã làm:** Thử scale 1/0,85 cho 135 Car, giữ đáy; E3 xuống 1/135, chưa kiểm trực quan. Đo bằng script, chưa có xác nhận Coach/T7.
