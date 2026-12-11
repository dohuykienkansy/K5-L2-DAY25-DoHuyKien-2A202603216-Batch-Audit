# Việc cần hoàn tất trước lock-d25 · T005

Hồ sơ này chưa được khóa/nộp. Không lấy việc đủ file hoặc tests pass thay cho kiểm thực tế.

1. **CVAT:** dịch vụ đang chạy 2.82.1; check_setup.py hiện yêu cầu ≥2.83 trong nhánh 2.x,
   nên đổi SDK sang 2.82 không đủ qua setup. Cần giải quyết phiên bản theo Coach/hạ tầng
   trước khi khẳng định tương thích. Không tự nâng Docker hay sửa cổng kiểm để bỏ lỗi.
2. **T1:** phép đo từ snapshot đã tái lập; nếu cần chứng minh thao tác T1 mới, thực hiện
   10 box đầu và thêm vật thiếu trên task một frame, xuất job và đo lại. Hiện chưa có job đó.
3. **T4:** mở các box gợi ý trong local/review_queue.csv (18 pass2 + 12 pass3 khác box).
   Mỗi lần mở ghi thêm dòng opened=Y, pass=2/3, reviewer=P1 vào audit_log.csv, mã/mức
   theo điều thực thấy. Kế hoạch 30/40 lượt, còn 10 dự phòng. Không chuyển các dòng N
   pass1 thành Y nếu chưa thực sự mở. Chỉ xác nhận lỗi cả lô khi ≥2/3 box cùng bằng chứng.
4. **Bản sửa:** lo1/lo4/lo6 là bản thử đo lại. Kiểm sau sửa tối thiểu 2 box khác/lô;
   cập nhật rechecked trong fix_log.csv. Đặc biệt phân xử L-Z Cyclist lo1, không sửa thêm
   chỉ để hết cờ. Hoàn tác nếu hình học thực tế xấu hơn. Không sửa lô sạch theo cờ lẻ.
5. **QC:** qc.csv có 60 box định danh và SHA256 đúng file hiện tại. Sau khi file cuối
   ổn định, nếu còn đổi hình học thì backup và rút lại. Chấm reviewer/code/level/note
   từ kiểm trực tiếp, OK để level trống. Hiện 60 dòng chưa chấm, không tự điền OK.
6. **Kết luận/tickets:** phân xử TK-1…4 bằng bằng chứng thực; cập nhật decision.md,
   diagnosis.json và báo cáo từ kết quả kiểm. Hold/Rework phải có root_cause đúng.
7. **Khóa:** chỉ sau khi QC hợp lệ, stage và chạy labkit --checkpoint lock thành công,
   commit rồi tạo tag lock-d25. Chưa được tạo tag này ở trạng thái hiện tại.
8. **T7/T8:** nhận đáp án Coach, ghi điều bỏ sót, chất vấn và quyết định giữ/đổi có số.
   Hoàn thiện slide/báo cáo. Nếu đổi quyết định sau khóa, dùng verdict_revised.json
   đúng whitelist. Qua checkpoint submit rồi mới commit và tag submit-d25.

Theo yêu cầu chủ repo: chỉ commit local; không push, không gửi LMS.
Không backdate commit/push hoặc nhận đã đạt hạn 15:00/17:25 khi không có bằng chứng.
