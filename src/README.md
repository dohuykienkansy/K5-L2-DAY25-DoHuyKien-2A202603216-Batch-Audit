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
vì vậy mẫu QC phải lấy từ đúng file cuối. Mọi phép sửa vẫn chờ Top/Side/camera.

## QC và bàn giao

`review_queue.py` tạo `local/review_queue.csv` gồm tọa độ, pp_id, số điểm, đáy,
gap và đề xuất mã từ script. Nó **không ghi kết quả chấm** vào qc.csv/audit_log.csv.
T4 dự kiến 18 box pass2 + 12 box pass3, ít nhất 2 box khác sau mỗi phép sửa;
60 dòng QC chỉ là mẫu đã rút. Sửa file nhãn sau QC thì backup mẫu rồi rút lại:

```powershell
.venv/Scripts/python.exe scripts/qc_sample.py draw data --group T005 --fixed ket-qua --out ket-qua/qc.csv
```

Công cụ draw từ chối ghi đè file có sẵn để bảo vệ phần đã chấm. Không tự đánh OK
chỉ vì không có cờ. T4/QC/T7 hiện chưa thực hiện, xem
[việc còn lại](../ket-qua/remaining_work.md). CVAT đang chạy 2.82.1 nhưng
check_setup.py hiện yêu cầu ≥2.83 và SDK khớp nhánh, trái với guide local đã cũ.
Không thay guard hoặc nâng server tự động chỉ để thông báo setup thành công.

## PDF 5 trang

Chỉ dùng văn bản/bảng số liệu, không ảnh VF/CVAT/BEV. Cần thêm `reportlab` để tạo,
`pymupdf` để render kiểm tra (không cần cho script đo lô):

```powershell
.venv/Scripts/python.exe -m pip install reportlab pymupdf
.venv/Scripts/python.exe src/make_presentation.py
```

Slide ghi rõ chờ T4/QC/T7, không nhận đã phản biện hay đã nghe đáp án.
Chỉ sau khi kiểm thực tế, hoàn thiện hồ sơ và checkpoint hợp lệ mới đặt
`lock-d25`/`submit-d25`. Theo yêu cầu chủ repo, không push.
