# Mốc đối chiếu pre-label Day 24 · T005

P1 · Frame `s02f10` · Nguồn nhãn đã có: Day 24 `local/pp_L1.json` và
`ket-qua/snapshots/r2_L1_K2.csv` (bản v1). Đây là đối chiếu lại dữ liệu Day 24,
**chưa có lượt thao tác CVAT T1 mới**. `local/run_t1.py` đã tái dựng
`local/t1_final.csv`: thay trạng thái của p1…p10 bằng trạng thái trong v1,
giữ p11…p28 như pre-label, thêm Bus m1 từ v1. Không coi bản tái dựng là job export mới.
ID công khai `p1…p10` là vị trí 1-based trong frame; `pp_id` trong JSON là thuộc tính riêng.

| So sánh | Giữ | Sửa | Xóa | Thêm | Công sửa |
| --- | ---: | ---: | ---: | ---: | ---: |
| pre → bản tái dựng 10 box + Bus | 27 | 1 | 0 | 1 | 1,5 |
| pre → Day 24 v1 | 19 | 4 | 5 | 1 | 4,5 |
| bản tái dựng → Day 24 v1 | 21 | 3 | 5 | 0 | 3,0 |

Chạy lại bằng `python scripts/prelabel.py cost <trước.csv> <sau.csv> --frame s02f10`
với các cặp file `local/t1_pre.csv`, `local/t1_final.csv`, `local/day24_v1.csv`.
Công sửa = `0,3*xóa + thêm + 0,5*sửa`. Vẽ mới 24 vật chuẩn tốn 24 đơn vị,
đối chiếu pre → v1 tốn 4,5, tiết kiệm `1 - 4,5/24 = 81,25%`.
Không dùng 29 box của bản tái dựng (còn box ma) làm mẫu số vẽ mới nhãn chuẩn.

`checks.py` Day 24 ghi nhận 16 cờ trên 28 box trong `local/t1_checks_flags.csv`:
`s02f10:p18` có E6/R_EGO_GHOST và E2/R_DAY. Script bỏ sót E5:
Bus `s02f10:m1` có trong v1 nhưng không có trong pre-label, dài 12,42 m, cự ly 18,6 m.

## Ba box có cơ sở tin từ đối chiếu nhãn

| Box | Class | Score | Số đo / bằng chứng |
| --- | --- | ---: | --- |
| s02f10:p1 | Car | 0,9518 | 11,0 m; lwh 4,23/1,86/1,42 m; giữ ở v1 |
| s02f10:p7 | Car | 0,8794 | 17,5 m; lwh 4,48/1,80/1,47 m; giữ ở v1 |
| s02f10:p8 | Car | 0,8595 | 11,3 m; đáy -1,84 m; giữ ở v1 |

## Ba box cần nghi ngờ

| Box | Class | Score | Số đo / bằng chứng |
| --- | --- | ---: | --- |
| s02f10:p18 | Car | 0,4512 | 0,3 m, gần ego; đã bị xóa khỏi v1 |
| s02f10:p26 | Car | 0,3546 | l=2,64 m, đáy -1,09 m; đã bị xóa khỏi v1 |
| s02f10:p28 | Car | 0,3194 | 42,8 m, đáy -0,11 m; đã bị xóa khỏi v1 |

Tôi ưu tiên tin Car gần, score cao khi đã đối chiếu nhãn v1; score không thay thế
kiểm camera/Side. Số 81,25% là công so với nhãn Day 24 v1, không phải kết quả Gold
ẩn hay phép đo thời gian thao tác mới. T1 nằm ngoài 6 lô Day 25, dùng 0/40 lượt soi.
