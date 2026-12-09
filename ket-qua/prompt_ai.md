# Nhờ trợ lý AI viết quy tắc kiểm · TODO-4 và TODO-5 (Người 2)

Người thực hiện: Người 2 · Phần việc: TODO-4, TODO-5, `ket-qua/prompt_ai.md`

## 1. Prompt đã dùng

> **1. Dữ liệu vào**
> - `dms/frames.csv`: cột `clip, frame, face_x1, face_y1, face_x2, face_y2, eye, mouth, head, gaze, can_review`.
>   `eye` thuộc {open, half, closed, occluded}; 30 fps; frame đánh số từ 0.
> - `dms/face_points.csv`: cột `clip, frame, group, skeleton, point_id, x, y, occluded, outside`.
>   `point_id` là 0–49 (Facial Landmark 50), `x`/`y` có thể rỗng, `occluded`/`outside` là 0/1.
>
> **2. Quy tắc** (chép từ guideline, không để AI tự đoán)
> - EAR mỗi mắt dùng 6 trên 8 điểm: mắt trái khoé (14, 18), cặp đứng (15, 21) và (17, 19);
>   mắt phải khoé (22, 26), cặp đứng (23, 29) và (25, 27). Công thức `EAR = tổng 2 cặp đứng / (2 × khoảng khoé)`.
> - Mức "mắt mở" của mỗi clip = **trung vị** EAR ở các frame có `eye=open` của chính clip đó, tính riêng từng mắt.
> - Cờ khi có **đoạn ≥ 5 frame liên tiếp** `eye=open` mà EAR < **45%** mức mở của mắt đó. Không dùng ngưỡng chung 0,2.
> - Bài 3: mỗi (clip, frame) kiểm 4 lỗi cấu trúc: Point ID lặp trong group; skeleton không có dòng nào;
>   điểm vừa `occluded=1` vừa `outside=1`; trái/phải **theo ảnh** (trung bình x của mắt trái 14–21 phải nhỏ hơn
>   mắt phải 22–29, lông mày trái 0–4 nhỏ hơn lông mày phải 5–9).
> - Gộp frame liền nhau thành đoạn `a-b` bằng `gop_frame()`.
>
> **3. Kết quả ra**
> Thêm dòng vào report với 7 cột `phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet`.
> Dùng mã quy tắc `ear_vs_nhan`, `trung_point_id`, `thieu_skeleton`, `occ_va_out`, `dao_trai_phai` trong `docs/ma-quy-tac.md`.
> `phan=dms`, `doi_tuong` là mã clip, `vi_tri` là `a-b` tính cả hai đầu.
>
> **4. Ràng buộc**
> Chỉ thư viện chuẩn (`math`, `statistics`, `csv`, `collections`); dưới 15 dòng mỗi quy tắc;
> không đọc ảnh/video; chỉ sửa trong `src/kiem_cabin.py`, không đụng `main()` hay các `todo` khác.

Không dán ảnh mặt hay video vào trợ lý AI. Chỉ gửi tên cột và kèm vài dòng toạ độ đã giả danh hoá.

## 2. Năm ca SAI cố ý

| # | Ca | Mô tả | Cờ mong đợi |
| --- | --- | --- | --- |
| 1 | TODO-4 | 20 frame `eye=open` EAR 0,30; sau đó 5 frame `eye=open` EAR 0,05 | 1 cờ `ear_vs_nhan` |
| 2 | TODO-4 | 8 frame `eye=open` EAR 0,05 | 1 cờ `ear_vs_nhan` |
| 3 | TODO-4 | 5 frame `eye=open` EAR 0,12 (vừa dưới 45% của 0,30) | 1 cờ `ear_vs_nhan` |
| 4 | TODO-4 | 6 frame `eye=open` EAR 0,10 với mắt ngang hẹp | 1 cờ `ear_vs_nhan` |
| 5 | TODO-4 | 5 frame `eye=open` EAR 0,13 (sát ngưỡng 0,135) | 1 cờ `ear_vs_nhan` |

## 3. Năm ca ĐÚNG

| # | Ca | Mô tả | Cờ mong đợi |
| --- | --- | --- | --- |
| 1 | TODO-4 | Chỉ 4 frame `eye=open` EAR 0,05 (dưới 5 frame) | 0 cờ |
| 2 | TODO-4 | 8 frame `eye=closed` EAR 0,05 | 0 cờ |
| 3 | TODO-4 | 8 frame `eye=half` EAR 0,05 | 0 cờ |
| 4 | TODO-4 | `eye=open` đều EAR 0,30, không tụt | 0 cờ |
| 5 | TODO-4 | Đeo kính: `eye=open` EAR 0,14 đều (ngưỡng chung 0,2 sẽ cờ nhầm) | 0 cờ |

Riêng TODO-5 cũng có bộ thử đối xứng (mỗi mục 5 sai / 5 đúng): Point ID lặp, frame không có điểm,
điểm vừa occluded vừa outside, mắt đảo trái/phải, lông mày đảo trái/phải; và các ca đúng là mặt đầy đủ,
mắt thiếu điểm nhưng còn skeleton, chỉ occluded, chỉ outside, thứ tự trái/phải đúng.

## 4. Kết quả kiểm chứng

Chạy bộ thử (`.\.venv\Scripts\python.exe tam\thu_todo45.py`):

- TODO-4: 5/5 ca sai ra đúng 1 cờ, 5/5 ca đúng ra 0 cờ.
- TODO-5: 5/5 ca sai ra đúng 1 cờ, 5/5 ca đúng ra 0 cờ.

Chạy trên lô luyện (`kiem_cabin.py luyen/CAB-L01` rồi `cham_report.py`):

| Mã đáp án | Loại | Vị trí | Cờ sinh ra | Khớp |
| --- | --- | --- | --- | --- |
| CAB-L01-009 | `nhan_mat_sai` | cab_9004 142-159 | `ear_vs_nhan` 142-159 | trúng |
| CAB-L01-004 | `dao_trai_phai` | cab_9002 160-190 | `dao_trai_phai` 160-190 | trúng (đáp án nới 3 frame) |
| CAB-L01-007 | `trung_point_id` | cab_9003 40-49 | `trung_point_id` 40-49 | trúng |
| CAB-L01-008 | `occ_va_out` | cab_9003 300-310 | `occ_va_out` 300-310 | trúng |
| CAB-L01-005 | `ear_thap_do_kinh` (la_loi=0) | cab_9002 0-359 | không có cờ | đúng, không cờ nhầm |

Recall theo loại lỗi của 2 phần này là 1/1 ở cả 4 loại bắt buộc. Không có cờ nào không khớp đáp án
(`Cờ không khớp đáp án nào: 0`), nên phần TODO-4/5 không tạo FP.

## 5. Chỗ phải sửa code AI viết

- **TODO-4, mắt đeo kính.** Bản AI đầu tiên dùng ngưỡng cố định 0,2 như video Day 21. Trên clip
  `cab_9002` (đeo kính, EAR lúc mở chỉ ~0,216) nó cờ nhầm gần như cả clip. Đã sửa: tính trung vị EAR
  `eye=open` của chính clip rồi lấy 45% làm ngưỡng.
- **TODO-4, gộp đoạn.** Bản đầu đếm từng frame rời rạc nên báo hàng chục cờ cho một lần nhắm mắt.
  Đã sửa: gom bằng `gop_frame()` và chỉ báo khi đoạn dài ≥ 5 frame.
- **TODO-5, "thiếu skeleton".** Bản đầu kiểm `có đủ mọi điểm của skeleton`, nên báo cả frame chỉ thiếu
  vài điểm (mắt bị che). Đã sửa theo đúng guideline: chỉ báo khi **không có dòng nào** thuộc skeleton đó.
- **TODO-5, trái/phải.** Bản đầu so sánh từng cặp điểm tương ứng. Đã sửa thành so trung bình x của cả
  nhóm trái với cả nhóm phải, đúng như mô tả "trái/phải tính theo ảnh".
