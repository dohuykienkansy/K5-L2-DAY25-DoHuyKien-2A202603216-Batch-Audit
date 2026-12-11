# TK-3 · Độ cao lệch có hệ thống

- **Mã:** TK-3
- **Batch:** lo6
- **Mức:** chinh (ưu tiên kiểm, chưa chấm mức lỗi trực quan)
- **Trạng thái:** mở
- **Kiểu:** L-Z
- **Hiện tượng:** Car n=128: median_base=-1,2297 m, median_gap=+0,5178 m; Cyclist gap=+0,5547 m.
- **Bằng chứng:** batch_report.json → lo6.evidence.statistics, batch_report_sau_sua.json;
  audit_log.csv dòng 17 (tính header=1) chỉ pass1/opened=N, không phải lượt xem camera.
- **Ví dụ:** s05f41:p1, Car,
  4.45 m, 2679 điểm, đáy -1.134 m. Chưa mở CVAT.
- **Tác động:** Thử dz=-0,5 m cho 192 box; Car base=-1,7297 m, gap=+0,0178 m; chưa kiểm Side.
- **Đề nghị:** Đối chiếu mặt đường từng frame, xác minh ≥2 box khác, phân biệt nhãn với sai ground/cảm biến.
- **Đã làm:** Thử dz=-0,5 m cho 192 box; Car base=-1,7297 m, gap=+0,0178 m; chưa kiểm Side. Đo bằng script, chưa có xác nhận Coach/T7.
