# Kế hoạch kiểm định · Nhóm T005 (Cá nhân · 202603216 · Đỗ Huy Kiên)

**Phạm vi dữ liệu (từ `check_setup.py --data data --counts`, 36 frame, 1.060 box ≤ 50 m):**
- `lo1` (6 frame, 219 box): `Car=141`, `Cyclist=69`, `Pedestrian=9`
- `lo2` (6 frame, 114 box): `Car=61`, `Cyclist=30`, `Pedestrian=13`, `Truck=8`, `Bus=2`
- `lo3` (6 frame, 183 box): `Car=138`, `Cyclist=38`, `Pedestrian=7`
- `lo4` (6 frame, 170 box): `Car=135`, `Cyclist=30`, `Pedestrian=5`
- `lo5` (6 frame, 182 box): `Car=123`, `Cyclist=49`, `Pedestrian=10`
- `lo6` (6 frame, 192 box): `Car=128`, `Cyclist=59`, `Pedestrian=5`

*(Lưu ý: `Bus` chỉ có 2 box và `Truck` có 8 box ở riêng `lo2`; `Pedestrian` chỉ 5–13 box/lô nên cần ngưỡng cỡ mẫu tối thiểu `n ≥ 5` hoặc `n ≥ 8` để tránh báo nhầm do mẫu quá nhỏ.)*

## 1. Giả thuyết (5 giả thuyết, mỗi giả thuyết có điều kiện bác bỏ bằng số)

- **H1 (`L-Z` — sai độ cao cả lô):** Có ít nhất 1 lô bị lệch độ cao đồng loạt trên lớp `Car` (hoặc nhiều lớp) do sai dịch chuyển `dz` hoặc hiệu chuẩn `z`, làm trung vị đáy box `z − h/2` lệch `> 0,25 m` so với đáy tham chiếu VF (`Car: −1,74 m`, `Cyclist: −1,56 m`, `Pedestrian: −1,46 m`) và lệch `> 0,20 m` so với mặt đất cục bộ `ctx.ground_z`. **Bác bỏ nếu** mọi lô đều có `|median(base) − REF_BASE| ≤ 0,15 m` và `|median(base − ground_z)| ≤ 0,15 m` ở mọi lớp có `n ≥ 8`.
- **H2 (`L-SIZE` — sai kích thước cả lô):** Có ít nhất 1 lô bị co giãn kích thước hệ thống trên một lớp (`Car` hoặc `Cyclist`), làm tỷ lệ box nằm trong Bảng 4.3 tụt xuống `< 70%` hoặc trung vị `(l, w, h)` của `Car` lệch `> 10%` so với chuẩn `4,42 × 1,80 × 1,55 m` và lệch rõ so với 5 lô còn lại. **Bác bỏ nếu** mọi lô đều có tỷ lệ trong Bảng 4.3 `≥ 85%` và tỷ số trung vị kích thước `Car` nằm trong `[0,92; 1,08]` ở cả 3 chiều.
- **H3 (`L-YAW` — ngược hướng cả lô):** Có ít nhất 1 lô bị xoay/ngược hướng hệ thống trên lớp `Cyclist` (hoặc `Car`), làm tỷ lệ `Cyclist` lệch góc yaw `> 135°` so với `Car` gần nhất trong bán kính `8 m` (`ctx.neighbors`) vượt `> 40%` (với `n ≥ 5` cặp) và cao hơn trung vị 6 lô ít nhất `+20` điểm %. **Bác bỏ nếu** tỷ lệ lệch hướng của 6 lô chênh nhau `≤ 15` điểm % và kiểm tra camera/LiDAR trên ≥ 2 box không thấy ngược đầu đồng loạt.
- **H4 (`L-XY` — lệch vị trí mặt bằng cả lô):** Có ít nhất 1 lô bị dịch chuyển ngang `(dx, dy)` có hệ thống, làm trung vị vector lệch `(tâm điểm LiDAR trong box − tâm box)` theo lớp vượt `> 0,30 m` (có hướng nhất quán, trên các box có `≥ 15` điểm) và/hoặc kéo tỷ lệ cờ thưa điểm `E6` tăng đột biến (`> 2×` trung vị 6 lô). **Bác bỏ nếu** mọi lô đều có `hypot(median_dx, median_dy) ≤ 0,20 m` (sau khi so với mặt bằng chung 6 lô) và tỷ lệ `E6` tương đồng giữa các lô.
- **H5 (`L-NONE` — lô sạch làm đối chứng):** Có ít nhất 1 lô không bị lỗi cả lô (chỉ tồn tại các lỗi lẻ tự nhiên của PointPillars như `E5`/`E6` ở dải xa `30–50 m`). **Bác bỏ nếu** cả 6/6 lô đều có chỉ số vượt ngưỡng lớn đồng thời xác nhận lặp trên `≥ 2/3` box mở kiểm.

## 2. Thống kê sẽ tính (script `src/batch_checks.py`)

| Chỉ số | Theo class | So với | Ngưỡng cảnh báo |
| --- | --- | --- | --- |
| Trung vị đáy box `z − h/2` | Car, Truck, Bus, Cyclist, Ped (`n ≥ 5`) | Đáy tham chiếu VF trong README (`−1,74 / −1,65 / −1,73 / −1,56 / −1,46 m`) | `|median − ref| > 0,25 m` |
| Trung vị `base − ctx.ground_z(box)` | Mỗi class (`n_ground ≥ 8`) | Mặt đất cục bộ (`0,00 m`) và 5 lô còn lại | `|median_gap| > 0,20 m` |
| Trung vị `(l, w, h)` và tỷ lệ box trong Bảng 4.3 | Mỗi class (`n ≥ 8`) | Bảng 4.3, chuẩn `Car 4,42 × 1,80 × 1,55 m` và 5 lô còn lại | Tỷ lệ trong Bảng 4.3 `< 0,70` hoặc tỷ số `Car` lệch `> 10%` |
| Trung vị vector lệch tâm `(mean_pts_xy − box_xy)` | Mỗi class (`n ≥ 8`, `≥ 15` điểm/box) | Mặt bằng 5 lô còn lại (tránh bias tự nhiên của tia LiDAR) | `hypot(mx, my) > 0,30 m` (hoặc lệch `> 0,25 m` so với trung vị 6 lô) |
| Tỷ lệ `Cyclist` lệch yaw `> 135°` so với `Car` gần nhất trong `8 m` | Cyclist (`n_pairs ≥ 5`) | 5 lô còn lại (chỉ là dấu hiệu, bắt buộc xác minh ≥ 2 box) | `ratio > 0,40` và cao hơn trung vị 6 lô `≥ 0,20` |
| Tỷ lệ box bị cảnh báo theo mã `E2`, `E3`, `E6` | Mỗi class (`n ≥ 8`) | Trung vị 6 lô | Tỷ lệ cờ `> 0,35` và `> 2×` trung vị 6 lô |

## 3. Ngân sách 40 lần mở box

| Batch | T1 đã mở | Vòng 2 | Vòng 3 | Dự phòng | Tổng |
| --- | ---: | ---: | ---: | ---: | ---: |
| lo1 | 0 | 3 | 2 | 2 | 7 |
| lo2 | 0 | 3 | 2 | 2 | 7 |
| lo3 | 0 | 3 | 2 | 2 | 7 |
| lo4 | 0 | 3 | 2 | 1 | 6 |
| lo5 | 0 | 3 | 2 | 1 | 6 |
| lo6 | 0 | 3 | 2 | 2 | 7 |
| **Cộng** | **0** | **18** | **12** | **10** | **40** |

*Ghi chú phân bổ:* T1 đo trên 1 frame Day 24 nên tốn `0` lượt của 6 lô hôm nay. `lo1` (219 box), `lo2` (đủ 5 class gồm `Truck`/`Bus`), `lo3` (183 box) và `lo6` (192 box) được bố trí thêm 1 lượt dự phòng (7 lượt/lô); `lo4` và `lo5` giữ 6 lượt/lô. Tổng cộng đúng **40** lượt.

**Cách rút box:**
- Với lô **có cờ script**: mở tối đa **3 box** ở Vòng 2 gồm `2` box có độ lệch lớn nhất ở cự ly rõ (`< 30 m`, nhiều điểm LiDAR) thuộc class bật cờ + `1` box ngẫu nhiên trong class đó (`random.seed("T005")`). Sau khi sửa cả lô, ở Vòng 3 mở ít nhất **2 box KHÁC** (chưa mở ở Vòng 2) để xác minh.
- Với lô **không có cờ script**: mở **2–3 box ngẫu nhiên** (`random.seed("T005")`, ưu tiên trải đều `Car` và `Cyclist`) để tránh bỏ sót lỗi script không bắt được (như `E1` trên xe đơn lẻ hoặc `E4`/`E5`).

## 4. Khi nào dừng, khi nào kết luận

- **Script cảnh báo một batch:** mở tối đa **3** box, kiểm tra góc nhìn bên (Side view), mặt bằng (Top view) và ảnh camera để xác nhận trước khi sửa cả batch.
- **Coi batch không có lỗi hàng loạt (`L-NONE`) khi:** không có chỉ số nào vượt ngưỡng lệch rõ rệt so với 5 lô còn lại; vẫn mở ngẫu nhiên **2–3** box để tránh bỏ sót và xác nhận chỉ có lỗi lẻ (nếu có) chứ không có lỗi lặp hệ thống.
- **Kết luận là lỗi hàng loạt (`L-Z`, `L-SIZE`, `L-YAW`, `L-XY`, `L-OTHER`) khi:** (1) chỉ số thống kê trên một class có cỡ mẫu đủ (`n ≥ 8`, hoặc `n_pairs ≥ 5` với `Cyclist`–`Car`) lệch rõ so với chuẩn và so với 5 lô còn lại, **VÀ** (2) ít nhất **2/3** box mở kiểm trực tiếp xác nhận cùng kiểu lỗi và cùng chiều sai lệch. Nếu chỉ dựa vào mẫu quá nhỏ hoặc bằng chứng mơ hồ thì chọn **Hold**, không báo lỗi bừa để tránh phạt lô sạch.
- **Khi nào dừng mở thêm:** dừng ngay khi đã đạt điều kiện kết luận ở trên hoặc chạm mức trần ngân sách phân bổ của lô; mọi điều chuyển từ cột `Dự phòng` giữa các lô sẽ ghi rõ thời điểm và lý do ở Mục 5.

## 5. Thay đổi sau khóa (ghi giờ và lý do)

-
- thay đổi 15:34: triển khai grid hỗ trợ điểm hai class cho L-XY và đối chiếu median peer cho L-Z/L-SIZE vì centroid LiDAR và ngưỡng tuyệt đối gây báo nhầm; giữ nguyên ngân sách 40, chưa có opened=Y. Đây là bổ sung hiện tại, không giả nhận đã push đúng hạn. Các ngưỡng thực chạy được ghi đầy đủ trong script_note.md.

- thay đổi 17:48: chuyển T4/QC sang ảnh và LiDAR local, kiểm nhanh xấp xỉ có AI hỗ trợ theo yêu cầu trực tiếp của chủ repo; không tải thêm lên Chrome/CVAT. Giữ seed T005 và ngân sách 40; thực dùng 31 (thêm 1 lần xem lại Cyclist lo5 qua hai camera), còn 9. Không backdate mốc kiểm hay giả nhận đã có T7.
