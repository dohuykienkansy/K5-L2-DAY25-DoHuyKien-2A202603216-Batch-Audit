# Quyết định 6 lô sau T4/QC local · T005 · P1

Seed QC: `random.seed("T005")` · lệnh: `python scripts/qc_sample.py draw data --group T005 --fixed ket-qua --out ket-qua/qc.csv` · số box: 60

Đã xem trực tiếp **60/60 mẫu**, không trùng, đúng SHA256 file cuối; mỗi lô ≥8.
T4 dùng **31/40 lượt**: 18 pass2, 12 pass3 và 1 lần mở lại cùng box bằng camera khác;
còn 9 lượt. Theo yêu cầu mới của chủ repo, thực hiện trên ảnh/LiDAR local, có AI hỗ trợ
quan sát camera + Top/Side; chấm nhanh xấp xỉ, không gọi đây là 60 lượt đã xem trong CVAT.
Ảnh đã vẽ nhãn và review sheet ở local/, không commit.

| Lô | QC | Chính | Nhẹ | Nặng | E6 | Quyết định |
| --- | --- | --- | --- | --- | --- | --- |
| lo1 | 8 | 6 | 1 | 0 | 5/8 (62.5%) | Release |
| lo2 | 9 | 1 | 3 | 0 | 0/9 (0.0%) | Release |
| lo3 | 11 | 8 | 1 | 0 | 5/11 (45.5%) | Release |
| lo4 | 10 | 6 | 1 | 0 | 5/10 (50.0%) | Release |
| lo5 | 10 | 5 | 1 | 0 | 5/10 (50.0%) | Release |
| lo6 | 12 | 7 | 2 | 0 | 7/12 (58.3%) | Release |

## Vì sao giữ Release dù summary tự động gợi ý Rework ở 5 lô?

Áp dụng đúng thứ tự cây quyết định README: **các lô khác cùng model cũng lệch tương tự
→ ghi lỗi model, lô vẫn Release**, rồi mới xét lỗi riêng của lô còn sót.
`qc_sample.py summary` chỉ nhìn tỷ lệ mã lặp >30% trong từng lô, không so sánh giữa lô.
Nó gợi ý Rework cho lo1/3/4/5/6 vì E6; đây là gợi ý cần đối chiếu, không phải quyết định cuối.

- E6 theo lô: 5/8, 0/9, 5/11, 5/10, 5/10, 7/12. Năm lô có E6 nằm trong
  khoảng 45,5–62,5%; tổng 27/51=52,9%. Đây là nhãn trên cây/cột/rào tái diễn,
  không có vector dịch/xoay/scale riêng của một lô. lo2 là đối chứng ít lỗi.
- Không đổi L-NONE thành L-OTHER chỉ để khớp các box ma; không sửa lô sạch theo vài lỗi lẻ.
- lo4/lo6 hết cờ hình học lô sau phép sửa và có xe thật xác minh. lo1 đã sửa dịch ngang;
  L-Z Cyclist còn lại bị chi phối bởi box trên cây/đối tượng nền trong mẫu QC,
  nên không hạ tiếp z trên mọi Cyclist để ép hết cảnh báo.
- Không có Gold 6 lô nên chưa biết công sửa chuẩn còn lại và chưa chứng minh điều kiện
  công cuối >1,2 lần công gốc. Không lấy số cờ box thay cho công sửa hay độ chính xác.

Release ở đây là kết luận bài toán **lỗi cả lô DAY25** theo README; các lỗi lẻ được giữ
minh bạch trong qc.csv và TK-4/TK-5 để đội model xử lý. Không có nghĩa 60/60 box đều đúng.
Không có mẫu thiếu vật lý nên không ghi qc_shortfall. File cuối và seed không thay đổi.

## Phạm vi còn hạn chế

Một số box xa/che khuất chỉ có nhận định xấp xỉ; ghi cụ thể trong từng note.
Đây là kết quả AI hỗ trợ quan sát; người học chưa đối soát độc lập toàn bộ.
**T7 đã nhận phản hồi của Coach qua học viên: ground truth là dữ liệu riêng phục vụ
chấm điểm, không công bố.** Vì vậy không chờ đáp án công khai và không ghi mã L-* hay
tham số sửa của Coach. Các quyết định giữ nguyên theo bằng chứng local, chưa được
xác nhận đúng/sai bằng bộ chấm kín. Không tạo verdict_revised.json vì không đổi phán quyết
sau một mốc khóa; các Hold của commit nháp đã đổi trước khóa.

T8 được hoàn thiện bằng tự phản biện có số liệu trong hai báo cáo và PDF; không nhận
đã có phiên chất vấn trực tiếp với Coach. Hai tag local lock-d25/submit-d25 sẽ ghi nhận
mốc hồ sơ theo quy trình. Không backdate, không tự push; chủ repo tự chạy lệnh bàn giao.
