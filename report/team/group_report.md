# Báo cáo nộp LAB DAY25 · T005 · K5-L2

Đỗ Huy Kiên · MSSV 202603216 (mã repo 2A202603216) · làm cá nhân · vai P1.
[TEAM](../../TEAM.md) · [bằng chứng](../../ket-qua/) · [cách chạy](../../src/README.md).

## T7 · Ground truth giữ kín để chấm

Theo phản hồi Coach do học viên cung cấp trong lần hoàn thiện hồ sơ, ground truth
là dữ liệu private phục vụ chấm điểm, **không công bố**. Đã khép việc chờ đáp án T7;
không có bảng mã lỗi/tham số của Coach để tự đối chiếu. Các kết luận dưới đây
là kết luận của người làm từ bằng chứng local, không phải đáp án đã được Coach xác nhận.
Không truy cập bộ chấm kín, không báo điểm, precision/recall hay công sửa Gold tự tạo.

## Tổng hợp T1–T6

T1 đã rà 14 bản xem local trên s02f10: p1…p10, Bus m1 và 3 ca nghi ngờ.
Chấp nhận 9 giữ/1 sửa chính trong 10 box đầu và thêm Bus có thật; bản local
được tái dựng từ v1 rồi kiểm lại, không gọi là export CVAT. Ba mức công là
1,5 /4,5 /3,0; so pre→v1 tiết kiệm 81,25% công so vẽ 24 vật chuẩn.

36 frame, 1.060 box ≤50 m trước sửa, 1.061 sau sửa do một Car lo1 qua biên 50 m.
Không thêm/xóa box Day25. T4 dùng 31/40 lượt, QC chấm 60/60 mẫu seed T005,
đúng hash file cuối, không trùng và ≥8 mỗi lô. Kết quả do AI hỗ trợ xem local
camera/Top/Side theo yêu cầu kiểm nhanh xấp xỉ; người học chưa đối soát độc lập mọi nhận định.

| Lô | Chẩn đoán gốc | Phép sửa giữ lại | QC kiểm nhanh | Tại lock | Cuối |
| --- | --- | --- | --- | --- | --- |
| lo1 | L-XY | dx=-0,4; dy=+0,35 m, toàn lô | 8: 6 chính, 1 nhẹ | Release | Release |
| lo2 | L-NONE | Không sửa | 9: 1 chính, 3 nhẹ | Release | Release |
| lo3 | L-NONE | Không sửa | 11: 8 chính, 1 nhẹ | Release | Release |
| lo4 | L-SIZE | Car ×1/0,85 cho l/w/h, giữ đáy | 10: 6 chính, 1 nhẹ | Release | Release |
| lo5 | L-NONE | Không sửa | 10: 5 chính, 1 nhẹ | Release | Release |
| lo6 | L-Z | dz=-0,5 m, toàn lô | 12: 7 chính, 2 nhẹ | Release | Release |

QC có 18 OK, 33 chính, 9 nhẹ, 0 nặng theo lần kiểm nhanh; đây không phải tỷ lệ lỗi
Gold toàn bộ quần thể. Giữ file lo1_fixed.json, lo4_fixed.json, lo6_fixed.json;
lo2/lo3/lo5 giữ nhãn gốc. Có 5 phiếu lỗi kèm định danh kiểm lại được.
Ảnh nhãn 252 camera và các card nằm ở local/, không trong Git. CVAT chỉ tạo task
lo1 #33/job #33 trước khi chủ repo chuyển sang phương án local; không nhận đã tạo đủ 6 task.

## T8 · Tự phản biện bằng văn bản

Các câu dưới đây là tự chất vấn từ hồ sơ, **không phải câu hỏi hay biên bản một
phiên chất vấn trực tiếp với Coach**.

**1. Tại sao lo1 còn cờ L-Z Cyclist mà vẫn giữ phép sửa ngang?**
Car/Cyclist thật trong T4 khớp điểm hơn khi dịch (-0,4;+0,35) m; hỗ trợ điểm Car
25086→36310. Trong 8 QC lo1 có 5 E6; 4/4 Cyclist mẫu nằm trên cây/đối tượng nền.
Một median tính trên class có box ma không đủ để hạ z toàn class. Giữ chẩn đoán
L-XY từ bằng chứng vật thật, ghi cờ L-Z còn lại và lỗi model minh bạch.

**2. Tại sao không xoay 180° Cyclist lo3?**
7/17 cặp đối hướng =41,18%, nhưng median peer=22,86%, chênh 18,32 điểm %,
thấp hơn điều kiện +20 điểm %. Camera có người/xe đỗ và lỗi class lẻ; chưa đủ
bằng chứng cho một lỗi yaw đồng loạt. PCA hình học cũng không phân biệt đầu/đuôi 180°.

**3. Tại sao summary gợi ý Rework ở 5 lô nhưng quyết định vẫn Release?**
Summary chỉ xét một mã chính/nặng lặp >30% trong từng lô. Theo thứ tự README,
phải so với các lô khác cùng model trước: E6 ở lo1/3/4/5/6 là 5/8, 5/11, 5/10,
5/10, 7/12 (45,5–62,5%; gộp 27/51=52,9%), cùng kiểu cây/cột/rào. Không có
một phép biến đổi riêng giải quyết những box đó. Ghi lỗi model trong TK-4/TK-5;
Release theo phạm vi lỗi cả lô, không nhận 60 box đều đúng hoặc nhãn đã hết lỗi.

**4. Bằng chứng nào giữ phép sửa và đâu là ca đã đổi ý?**
lo4 E3 48→1 trên 135 Car, đáy được giữ; hai Car thật QC s03f52:p12/s04f27:p5
xác minh sau sửa. lo6 median_gap Car 0,5178→0,0178 m, hai box khác được xem.
Ca đổi ý: Cyclist lo5 s05f19:p23 có 512 điểm tưởng đáng tin; xem lại cam01/cam06
cho thấy tâm ở bụi cây, ghi E6. Nháp Hold chuyển Release sau đối chiếu local,
**trước lock**. Sau lock giữ nguyên quyết định; không tạo verdict_revised.json.

**5. Có công sửa Gold, precision/recall và số E5 toàn bộ lô không?**
Chưa kiểm được các đại lượng đó. Coach xác nhận ground truth là dữ liệu riêng để
chấm, không công bố, nên không tự tính điểm hay tạo đáp án thay Coach. Chưa quét
độc lập mọi camera để đếm toàn bộ E5. Con số 81,25% chỉ là công T1 so với nhãn
v1 Day24 của học viên (4,5/24), không phải chất lượng theo bộ chấm kín Day25.

**6. Có vượt ngân sách khi xem thêm ảnh và có nhận đã làm đủ CVAT không?**
T4 gồm 18 pass2 +12 pass3 +1 xem lại =31/40, còn 9. QC 60 mẫu và 14 bản xem T1
ngoài 6 lô không tính vào 40. Chủ repo yêu cầu xem local để tăng tốc, nên ghi rõ
AI hỗ trợ xem camera/Top/Side xấp xỉ; không nhận đã chấm 60 lượt trong CVAT.

## Điều rút ra và giới hạn sau phản hồi T7

Điều bỏ sót thực tế là E6 nhiều điểm (512 điểm vẫn có thể là bụi cây), E4 khó bắt
bằng hình học, và ground proxy có thể báo nhầm ở nền cao. Đây là bài học từ kiểm
local, không phải nhận đã biết các lỗi ẩn của Coach. Việc ground truth không công bố
không thay đổi bằng chứng, seed, file cuối hoặc quyết định đã khóa.

## Tự soát và mốc bàn giao

- Bộ kiểm thử: **64 passed**. Các checkpoint **plan/script/audit/lock/submit đạt**
  cấu trúc và hợp đồng dữ liệu ở lần soát cuối; không đồng nghĩa đã được chấm điểm nội dung.
- lock-d25 trỏ commit **00dc533**. Hồ sơ T1–T6 đã khóa ở commit này.
- Sau lock chỉ đổi **ket-qua/present.pdf** và **hai báo cáo report/team/**,
  đúng whitelist. Tag submit-d25 trỏ commit nộp cuối chứa ba thay đổi này.
- GitHub remote được kiểm read-only: main đang ở fe13b83, chưa có hai tag nộp.
  Agent không push, không backdate; tag/commit là thời điểm hoàn thiện thực tế.
- Người học tự chạy lệnh push trong src/README.md rồi nộp URL fork qua LMS.
