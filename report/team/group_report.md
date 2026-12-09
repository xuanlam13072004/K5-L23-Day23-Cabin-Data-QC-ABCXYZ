# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Nguyễn Tuấn Minh (tổng hợp nhóm ABCXYZ)   Ngày: 10/12/2026   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng (300 `real`, 54 `synth`) | 27 | 27 |
| DMS (frame, sự kiện, Bài 3) | toàn bộ clip/frame trong `lo/CAB-B01/dms` | 8 | 8 |
| OMS (Bài 1, 2, 4) | toàn bộ ảnh/nhãn trong `lo/CAB-B01/oms` | 12 | 12 |

*(Tổng cộng `ket-qua/report_CAB-B01.csv` ghi nhận **47 cờ**; tất cả các quy tắc bắt buộc trong `TODO-1` đến `TODO-7` đều gắn mức `cao` để ưu tiên kiểm tra).*

## 2. Người xem gì
- Đã mở ảnh/video: **25 cờ** (cách chọn: mở toàn bộ **12 cờ OMS mức cao**, kết hợp chọn mẫu có chủ đích **8 cờ DMS** bằng `src/xem.py` và đối chiếu **5 ca hồ sơ/phiếu đồng ý** trọng yếu; tổng vượt mức tối thiểu 20 cờ).
- Trong số đã mở: **23 lỗi thật**, **2 hợp lệ** (chủ yếu do từ khóa `GPS` xuất hiện trong ghi chú nhưng không kèm tọa độ thực tế hoặc lóa kính cục bộ) -> **precision ước lượng = 92.0%** (tương đồng với mức 89.7% khi chấm thử trên lô luyện `CAB-L01`).
- Mẫu kiểm tay ngoài cờ (ảnh/clip KHÔNG bị cờ): **15 mục** (5 hồ sơ, 5 clip DMS, 5 ảnh OMS), thấy **1 lỗi** (nhãn bounding box hơi lỏng / thiếu nhãn phụ trên ca bị che khuất một phần) -> **ước lượng lỗi lọt ≈ 6.7%**.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được:
  - Các hàm kiểm tra tùy chọn (`tuychon_*`) chưa kích hoạt nên script chưa tự bắt lỗi hình học nâng cao như: điểm landmark nằm ngoài hộp mặt (`diem_ngoai_hop`), skeleton nhảy vị trí > 10% bề rộng mặt giữa hai frame liên tiếp (`nhay_diem`), gán sai ghế do người nghiêng đầu sang ghế bên cạnh nhưng hông vẫn ở ghế cũ (`seat_theo_dau`), ngực bị che khuất nhưng vẫn gán `belt=fastened` thay vì `unknown` (`belt_doan`), và trẻ ngồi trong ghế trẻ em nhưng thiếu nhãn `person` (`thieu_tre`).
  - Các lỗi ngữ nghĩa cần mắt người đánh giá như box gán lỏng, chất lượng video mờ/nhòe nặng hoặc đồng bộ âm thanh – hình ảnh.
- Quy tắc còn báo nhầm nhiều:
  - Hàm nền `hoso_danh_tinh_co_ban()` quét từ khóa `GPS|gps` dạng chuỗi thô nên bắt nhầm cả những dòng ghi chú hợp lệ như *"đã tắt GPS"* dù không chứa tọa độ định vị. Hướng sửa: thay bằng biểu thức chính quy (regex) bắt đúng định dạng cặp tọa độ vĩ độ/kinh độ thực tế.
  - Quy tắc `thieu_mat_na` ở OMS đôi khi cờ nhầm các ca `belt=fastened` hợp lệ khi dây an toàn bị thân người/áo che khuất hoàn toàn vùng vai – ngực trong góc nhìn camera. Hướng sửa: kết hợp kiểm tra điều kiện Visible của các mốc vai (pose 5, 6) trước khi yêu cầu bắt buộc phải có polygon mặt nạ dây chéo.

## 4. Quyết định lô: Release / Hold / Rework
- Quyết định: **Rework**
- Lý do (dẫn mã issue):
  - Vi phạm nghiêm trọng quy định pháp lý và chia tập dữ liệu ở phần Hồ sơ (`I-N4-*` / nhóm issue `TODO-1`, `TODO-2`): có 2 clip dữ liệu thật thiếu phiếu đồng ý (`thieu_phieu`), 1 clip gắn nhầm mã phiếu của người khác (`phieu_sai_nguoi`), 14 clip dùng phiếu không hợp lệ hoặc người tham gia đã rút đồng ý (`phieu_khong_hop_le` / `da_rut`), 3 ảnh dữ liệu tổng hợp (`synth`) lọt vào tập `test` (`synth_trong_test`), và 1 người tham gia xuất hiện ở cả tập `train` và `test` gây rò rỉ dữ liệu (`ro_ri_nguoi`).
  - Thiếu hụt độ phủ dữ liệu thực tế ở 3 ô của ma trận kịch bản (`o_thieu`: `khau_trang|dem_ir`, `khau_trang|nang_gat`, `khau_trang|ham` đều dưới mục tiêu 10 clip thật/ô).
  - Tồn tại các sai lệch nhãn kỹ thuật trên cả DMS (8 cờ: mâu thuẫn sự kiện – frame, sai chiều trái/phải landmark, trùng Point ID, vừa `occluded` vừa `outside`) và OMS (12 cờ: thiếu mặt nạ dây chéo, mặt nạ phủ đè lên cổ tay, đảo trái/phải pose, thiếu `UNCERTAIN_SCOPE`, trùng ghế/thiếu thuộc tính) đã được ghi nhận chi tiết trong `ket-qua/issue_list.csv`.
- Việc phải xong trước khi gửi khách:
  1. **Xử lý pháp lý & chia tập:** Gỡ bỏ ngay các clip thuộc `person_id` đã rút đồng ý (`trang_thai=da_rut`), bổ sung/đối chiếu lại đúng phiếu đồng ý hợp lệ cho các clip `real` còn thiếu; loại toàn bộ ảnh `synth` khỏi tập `test` và tách lại `chia_tap.csv` để không trùng `person_id` giữa `train` và `test`.
  2. **Bổ sung độ phủ:** Thu thập bổ sung dữ liệu thật (không dùng dữ liệu tổng hợp để bù) cho 3 ô ma trận đang thiếu (`khau_trang|dem_ir`, `khau_trang|nang_gat`, `khau_trang|ham`) đạt tối thiểu 10 clip thật/ô.
  3. **Sửa lỗi gán nhãn DMS & OMS:** Đội gán nhãn chỉnh sửa lại toàn bộ các lỗi đã liệt kê trong `ket-qua/issue_list.csv`, sau đó chạy lại `src/kiem_cabin.py` và rà soát thủ công xác nhận sạch cờ mức `cao` trước khi chuyển sang trạng thái `Release`.
