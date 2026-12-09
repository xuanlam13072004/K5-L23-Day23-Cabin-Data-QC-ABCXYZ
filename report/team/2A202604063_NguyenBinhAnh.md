# Báo cáo cá nhân · Day 23

- MSSV: 2A202604063
- Họ và tên: Nguyễn Bình Anh
- Tên nhóm: K5-L23 · Cabin Data QC (Người 2)

## Phần việc và bằng chứng

### TODO-4 · EAR đối chiếu nhãn eye (`ear_vs_nhan`)

Đã hoàn thành trong `src/kiem_cabin.py` → `todo4_dms_ear`.

- EAR mỗi mắt tính trên 6/8 điểm theo `EAR_DIEM` trong `src/cabin_chuan.py`:
  mắt trái khoé 14–18, cặp đứng 15–21 và 17–19; mắt phải khoé 22–26, cặp đứng 23–29 và 25–27.
- Mức "mắt mở" = **trung vị** EAR ở các frame `eye=open` của **chính clip đó**, tính **riêng từng mắt**.
  Ngưỡng = 45% mức mở. Không dùng ngưỡng chung 0,2.
- Chỉ báo khi có **đoạn liên tiếp ≥ 5 frame** `eye=open` dưới ngưỡng, gộp bằng `gop_frame()`.
- Lý do không dùng 0,2: clip `cab_9002` trong lô luyện có người đeo kính, EAR lúc mở chỉ ~0,216.
  Ngưỡng chung sẽ cờ nhầm gần cả clip. Đáp án CAB-L01-005 là ca hợp lệ cho đúng tình huống này.

Bằng chứng trên lô luyện: cờ `ear_vs_nhan` tại `cab_9004 142-159` khớp đáp án **CAB-L01-009**
(`nhan_mat_sai`: eye ghi open trong khi mắt nhắm thật, EAR ~0,05). Clip đeo kính `cab_9002` không bị cờ.

### TODO-5 · Cấu trúc Facial Landmark 50 (`src/kiem_cabin.py` → `todo5_bai3_cau_truc`)

Đã hoàn thành 4 kiểm tra cho mỗi (clip, frame) của `dms/face_points.csv`:

| Mã quy tắc | Điều kiện báo |
| --- | --- |
| `trung_point_id` | Một `point_id` xuất hiện nhiều hơn 1 lần trong frame |
| `thieu_skeleton` | Không có dòng nào thuộc một skeleton trong `SKELETON` |
| `occ_va_out` | Cùng một điểm có `occluded=1` và `outside=1` |
| `dao_trai_phai` | Trung bình x của mắt trái (14–21) ≥ mắt phải (22–29), hoặc lông mày trái (0–4) ≥ lông mày phải (5–9) |

Trái/phải tính **theo ảnh**, không theo người quay. Các frame liền nhau được gộp thành đoạn `a-b`.

Bằng chứng trên lô luyện: `dao_trai_phai` tại `cab_9002 160-190` khớp **CAB-L01-004**;
`trung_point_id` tại `cab_9003 40-49` khớp **CAB-L01-007**; `occ_va_out` tại `cab_9003 300-310`
khớp **CAB-L01-008**. Ca khẩu trang CAB-L01-012 (môi Outside, mouth=occluded là đúng) không bị cờ.

### `ket-qua/prompt_ai.md`

Đã hoàn thiện theo mẫu `mau/prompt_ai.md`, đủ 4 phần của prompt (dữ liệu vào, quy tắc, kết quả ra,
ràng buộc), bộ thử biên 5 ca sai / 5 ca đúng cho mỗi TODO, kết quả kiểm chứng và các chỗ phải sửa
code do AI viết.

### Kết quả đo

| Chỉ số | Trước | Sau TODO-4/5 |
| --- | --- | --- |
| Cờ trên lô luyện CAB-L01 | 30 | 34 |
| Trúng riêng biệt | 8 | 12 |
| Precision bắt buộc | 26,7% | 35,3% |
| Recall bắt buộc | 30,8% (8/26) | **46,2% (12/26)** |
| Cờ không khớp đáp án nào (FP ngoài đáp án) | 0 | **0** |
| Recall 4 loại lỗi TODO-4/5 | 0/4 | **4/4** |

Bộ thử riêng (`tam/thu_todo45.py`): TODO-4 và TODO-5 mỗi phần đạt 5/5 ca sai ra đủ cờ, 5/5 ca đúng ra 0 cờ.
`tests/test_qc.py`: 8 passed.

### Cờ TODO-4/5 trên lô chấm CAB-B01 (6 cờ, từ `tam/r_b01_todo45.csv`)

**Đã kiểm tay: 6/6 là lỗi thật (True Positive), 0 cờ nhầm.** Tôi đã chạy `xem.py` và mở ảnh từng cờ để xác nhận.
Chi tiết đã ghi thành 6 dòng issue trong `tam/issue_todo45_xac_nhan.csv` để Thành viên 3 ghép vào `ket-qua/issue_list.csv`.

| Đối tượng | Vị trí | Mã quy tắc | Xác nhận | Bằng chứng đã mở |
| --- | --- | --- | --- | --- |
| cab_1002 | 30-60 | `dao_trai_phai` | Lỗi thật (TP) — đảo trái/phải 31 frame; cụm mắt/lông mày trái (0–4, 14–21) gắn sang phải ảnh và ngược lại | `xem_cab_1002_f45.png` |
| cab_1003 | 154-171 | `ear_vs_nhan` | Lỗi thật (TP) — EAR mắt trái ~0,03–0,05 (< 45% mức mở) suốt 18 frame nhưng nhãn vẫn `eye=open` | `xem_cab_1003_ear.png` |
| cab_1004 | 92-109 | `ear_vs_nhan` | Lỗi thật (TP) — hai mắt còn nhắm (EAR ~0,05) khớp sự kiện `eyes_closed` đến frame 109, nhưng nhãn `eye` chuyển sớm sang `open` từ frame 92 | `xem_cab_1004_ear.png` |
| cab_1005 | 200-209 | `trung_point_id` | Lỗi thật (TP) — lặp `point_id` trong cùng frame của `face_points.csv` suốt 10 frame | `xem_cab_1005_f204.png` |
| cab_1006 | 20-80 | `thieu_skeleton` | Lỗi thật (TP) — thiếu hoàn toàn skeleton `longmayphai` (ID 5–9) suốt 61 frame | `xem_cab_1006_f50.png` |
| cab_1006 | 220-230 | `occ_va_out` | Lỗi thật (TP) — mâu thuẫn `occluded=1` và `outside=1` đồng thời trên cùng điểm landmark (vật che trắng góc trên trái khung mặt) | `xem_cab_1006_f225.png` |

Ước lượng precision riêng phần TODO-4/5 trên CAB-B01: **6/6 = 100%** (mẫu nhỏ, chỉ gồm các cờ hai phần này sinh ra).
Tổng report CAB-B01 hiện tại (sau khi gộp TODO-4, 5, 6, 7): **79 cờ**, tất cả mức cao.
TODO-4/5 đóng góp 6/79 tổng số cờ, tương đương 6/8 = 75% số cờ của phần DMS.

## Tổng hợp nhóm

Cập nhật lúc: sau khi `main` đã gộp TODO-4, 5, 6, 7 (commit `f819755`).

### Đã có số liệu thật (tôi tự chạy trên `main`)

| Mục | Kết quả |
| --- | --- |
| Chạy tổng `python src/kiem_cabin.py lo/CAB-B01` | **79 cờ**, trong đó **79/79 mức cao** |
| Phân bố theo phần | `hoso` 59 · `dms` 8 · `oms` 12 |
| Đo trên lô luyện CAB-L01 | precision 40,0%, **recall 61,5% (16/26)**, điểm script 15/40 |

Chưa đạt mục tiêu nhóm (≥ 80% recall, ≥ 70% precision). Phần kéo precision xuống chủ yếu là 56 cờ
`hoso thieu_phieu` do TODO-1 chưa làm.

### Đóng góp thực tế của TODO-4/5

6 cờ do TODO-4/5 sinh ra trên CAB-B01, tức **6/79 ≈ 7,6%** tổng số cờ, nhưng chiếm **6/8 = 75%** số cờ của phần DMS.
Cả 6 đã kiểm tay và đã nằm trong `ket-qua/issue_list.csv` với mã `I-N2-01` đến `I-N2-06` (cột `nguoi_xu_ly` = `N2`).

### Còn chờ nhóm

- `ket-qua/report_CAB-B01.csv`: **chưa có trên `origin/main`** → [CHỜ TÍCH HỢP NHÓM]
- `ket-qua/issue_list.csv` hiện có **18 dòng** (12 OMS của Thành viên 3 + 6 DMS của tôi), còn thiếu so với mức ≥ 20 để đạt yêu cầu → [CHỜ TÍCH HỢP NHÓM]
- `report/team/group_report.md` vẫn là khung mẫu, 12 dòng còn ký hiệu `…`, chưa có quyết định lô → [CHỜ TÍCH HỢP NHÓM]
- Điểm script cả nhóm đạt mục tiêu ≥ 80% recall / ≥ 70% precision: **chưa đạt** (đang 61,5% / 40,0%) → [CHỜ TÍCH HỢP NHÓM]

## Điều rút ra

Một cờ `ear_vs_nhan` không tự nói lên là lỗi ở đâu. Ở `cab_9004 142-159` nhãn `eye=open` sai vì mắt
nhắm thật (đáp án CAB-L01-009). Nhưng EAR thấp cũng có thể do điểm Bài 3 lệch khi đeo kính hoặc lóa
sáng, lúc đó phải sửa điểm chứ không phải sửa nhãn. Vì vậy cờ được ghi như một câu hỏi, và người kiểm
phải mở video mới chốt được.

Một lỗi có thể bỏ lọt: `thieu_skeleton` chỉ báo khi cả skeleton không còn dòng nào. Nếu annotation
thiếu đúng một hai điểm (ví dụ mắt chỉ còn 4/8 điểm), script không báo. Tôi xử lý bằng cách
không cờ các frame đó, nhưng khi kiểm tay nên xem thêm cột `NGUONG_VISIBLE` trong `cabin_chuan.py`
để đối chiếu ngưỡng số điểm tối thiểu của từng skeleton.

Thêm một điều rút ra từ lượt kiểm tay 6/6 cờ trên CAB-B01: cả 6 cờ đều là lỗi thật, nhưng mỗi cờ cần
một hành động khác nhau. Với `ear_vs_nhan` phải mở video để phân biệt "sửa nhãn eye" và "sửa điểm
Bài 3", còn với `trung_point_id` và `occ_va_out` thì chỉ cần sửa lại annotation. Vì vậy cột
`viec_can_lam` trong issue list nên ghi rõ quyết định thay vì chỉ ghi "kiểm tra".

## Ô 5 · Tự chấm (theo `mau/tu_cham.csv`)

| nhom_ky_nang | buoi | diem_1_den_3 | bang_chung (1 câu) | viec_cu_the_truoc_Day24 |
| --- | --- | --- | --- | --- |
| Thu thập (theo yêu cầu, theo lỗi model, dataset công khai) | Day 16 | — | Không thuộc phạm vi bài Day 23 | Điền nếu đã làm buổi này |
| Synthetic & domain gap | Day 17–18 | — | Không thuộc phạm vi bài Day 23 | Điền nếu đã làm buổi này |
| Pipeline & active learning | Day 19 | — | Không thuộc phạm vi bài Day 23 | Điền nếu đã làm buổi này |
| Road elements & SVM | Day 20 | — | Không thuộc phạm vi bài Day 23 | Điền nếu đã làm buổi này |
| Gán nhãn DMS & OMS | Day 21–22 | — | Không thuộc phạm vi bài Day 23 | Điền nếu đã làm buổi này |
| Cabin: thu, đồng ý, script QC | Day 23 | 3 | Viết TODO-4 và TODO-5, đạt 4/4 loại lỗi trên CAB-L01 với 0 FP (recall 46,2%), kiểm tay 6/6 cờ CAB-B01 là lỗi thật, hoàn thiện ket-qua/prompt_ai.md với bộ thử 5 sai / 5 đúng. | Sau khi merge: chạy lại CAB-B01, điền số liệu nhóm vào báo cáo cá nhân và nộp Ô 5 lên LMS |

Ghi chú: Ô 5 phải được sao chép thành `local/tu_cham_2A202604063.csv` và nộp riêng trên LMS.
Bảng trên là bản nháp để điền vào file đó.
