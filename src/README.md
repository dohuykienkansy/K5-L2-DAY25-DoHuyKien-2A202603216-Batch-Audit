# Chạy lại bằng chứng DAY25 · T005

Dùng Python 3.12 trong `.venv`. Ví dụ PowerShell:

```powershell
$env:PYTHONUTF8 = '1'
.venv/Scripts/python.exe src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
.venv/Scripts/python.exe src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json
.venv/Scripts/python.exe scripts/audit_report.py ket-qua/audit_log.csv
.venv/Scripts/python.exe scripts/qc_sample.py summary ket-qua/qc.csv --data data --fixed ket-qua
.venv/Scripts/python.exe src/review_queue.py
.venv/Scripts/python.exe -m pytest -q
```

`PYTHONUTF8=1` được truyền cho cả subprocess, tránh lỗi mã hóa tiếng Việt trên Windows.
Các tests dùng synthetic/fake CVAT, không thay thế kiểm trực quan dữ liệu thật.

## Ba phép thử sửa đang giữ

Chỉ chạy khi file đích chưa tồn tại, tránh ghi đè kết quả đã kiểm:

```powershell
.venv/Scripts/python.exe scripts/fix_lot.py data/lo1/prelabel.json --out ket-qua/lo1_fixed.json --dx -0.4 --dy 0.35
.venv/Scripts/python.exe scripts/fix_lot.py data/lo4/prelabel.json --out ket-qua/lo4_fixed.json --class Car --scale-l 1.1764705882352942 --scale-w 1.1764705882352942 --scale-h 1.1764705882352942 --keep-base
.venv/Scripts/python.exe scripts/fix_lot.py data/lo6/prelabel.json --out ket-qua/lo6_fixed.json --dz -0.5
```

Không sửa metadata hoặc bỏ frame. Phép dịch có thể đưa box qua biên 50 m,
vì vậy mẫu QC phải lấy từ đúng file cuối. Các phép sửa đã được kiểm nhanh bằng Top/Side/camera local, có AI hỗ trợ.

## QC và bàn giao

`review_queue.py` tạo `local/review_queue.csv` gồm tọa độ, pp_id, số điểm, đáy,
gap và đề xuất mã từ script. Nó **không ghi kết quả chấm** vào qc.csv/audit_log.csv.
T4 đã xem 31 lượt local: 18 pass2 + 12 pass3 + 1 lần xem lại bằng camera khác.
60 QC đã chấm, giữ đúng file cuối và SHA256. Đây là AI hỗ trợ quan sát xấp xỉ,
không phải lượt người học đối soát độc lập hoặc 60 lượt thao tác trong CVAT.

Theo yêu cầu mới của chủ repo, dùng ảnh/LiDAR có sẵn trên máy thay cho tải thêm
lên Chrome/CVAT. Tạo bản xem và 252 ảnh có nhãn bằng:

```powershell
.venv/Scripts/python.exe src/local_review.py --annotated local/annotated
```

Mở `local/annotated/index.html`. Phép chiếu dùng calib và méo ảnh có sẵn,
ảnh gốc không đổi; các bản ảnh vẫn giữ lỗi lẻ đã ghi QC. Không đưa ảnh vào Git.
`apply_local_reviews.py` nhận kết quả đã quan sát từ local/review_findings.json,
không suy OK từ cờ script, và từ chối ghi trùng khi audit đã có lượt mở.
Một lần mở lại đã được ghi với `--revisit 60`.

Nếu đổi hình học sau QC, backup và rút lại mẫu bằng qc_sample.py draw; không dùng
mẫu đã chấm với file nhãn khác hash. Xem [trạng thái bàn giao](../ket-qua/remaining_work.md).
CVAT mới có task lo1 #33; phiên bản server 2.82.1 vẫn dưới guard ≥2.83 của check_setup.
Phương án local không phụ thuộc server và không thay guard để ép pass setup.

## PDF 5 trang

Chỉ dùng văn bản/bảng số liệu, không ảnh VF/CVAT/BEV. Cần thêm `reportlab` để tạo,
`pymupdf` để render kiểm tra (không cần cho script đo lô):

```powershell
.venv/Scripts/python.exe -m pip install reportlab pymupdf
.venv/Scripts/python.exe src/make_presentation.py
```

Slide dùng số T1/T4/QC thực đã rà và phản hồi Coach: ground truth là dữ liệu riêng
để chấm, không công bố. Tự phản biện bằng văn bản nằm trong report/team/.

## Bàn giao Git

Theo yêu cầu hoàn thiện hồ sơ nộp, chuẩn bị hai tag local lock-d25/submit-d25;
chỉ các slide/báo cáo được thay sau lock theo SUBMISSION.md. Agent không push.
Sau khi kiểm lại tag và nhánh main, chủ repo có thể push nguyên bộ:

```powershell
git push --atomic origin HEAD:refs/heads/main refs/tags/lock-d25 refs/tags/submit-d25
```

Không dùng --force. Bản commit/tag mang thời điểm hoàn thiện thực tế, không chứng
minh đã push đúng hạn trên lớp. Chủ repo tự nộp URL fork qua LMS.

