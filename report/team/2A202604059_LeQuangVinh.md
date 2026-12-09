# Báo cáo cá nhân · Day 23

- MSSV: 2A202604059
- Họ và tên: Lê Quang Vinh
- Tên nhóm: K5-L23-Day23-Cabin-Data-QC-ABCXYZ (Người 1)

## Phần việc và bằng chứng

- **Hoàn thiện TODO-3 (`todo3_dms_su_kien_vs_frame` trong `src/kiem_cabin.py`):**
  - Đối chiếu hai chiều giữa bảng sự kiện (`dms/events.csv`) và nhãn từng frame (`dms/frames.csv`) theo quy ước DMS (30 fps; ngưỡng `eyes_closed` ≥ 16 frame, `yawn` và `phone` ≥ 30 frame).
  - Bắt 4 nhóm lỗi theo mã quy tắc QC: `gia_tri_khong_hop_le` (nhãn `eye`, `mouth`, `head`, `gaze` nằm ngoài `GIA_TRI`), `su_kien_vs_frame` (sự kiện `eyes_closed` chứa frame `eye=open`; sự kiện `yawn`/`phone` có tỷ lệ frame khớp nhãn dưới 50%), `frame_thieu_su_kien` (đoạn liên tiếp đủ độ dài nhưng không có sự kiện cùng loại phủ ≥ 50%), và `chong_lan` (hai sự kiện cùng loại giao nhau về thời gian).
- **Tích hợp mã nguồn, chấm thử lô luyện & xuất báo cáo lô chấm:**
  - Đồng bộ code với nhóm trên nhánh `main` (`git stash` / `git pull` / `git stash pop`), tích hợp đầy đủ `TODO-1` đến `TODO-7` vào `src/kiem_cabin.py` và loại bỏ hàm kiểm phiếu thô sơ `hoso_thieu_phieu_co_ban` trong `main()`.
  - Chạy chấm thử trên lô luyện `luyen/CAB-L01` bằng `src/cham_report.py` đối chiếu với `luyen/dap_an_CAB-L01.csv`: đạt **precision 89.7%**, **recall 100.0% (26/26)** và **40/40 điểm script bắt buộc**, toàn bộ các lỗi thuộc `TODO-3` (`ngap_lech`, `nham_khong_su_kien`, `nhan_mat_sai`) đều trúng `1/1`, không có cờ DMS dư ngoài đáp án.
  - Chạy `python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv` để xuất báo cáo QC phục vụ nhóm tổng hợp `ket-qua/issue_list.csv` và đánh giá Ô 4.

## Điều rút ra

- **Cờ cần kiểm tay và lỗi dễ trùng/bỏ lọt:**
  - Trên `luyen/CAB-L01`, ban đầu khi đối chiếu hai chiều giữa `events.csv` và `frames.csv`, script sinh ra 2 cờ dư không khớp đáp án: (1) ở `cab_9003` (frame `100-239`), sự kiện `phone` bị gõ đảo `start > end` (`239` và `100`, vốn đã thuộc lỗi `end_nho_hon_start`), nếu bỏ qua dòng này thì phần quét ngược sẽ tưởng đoạn `gaze=phone` dài 140 frame bị thiếu sự kiện; (2) ở `cab_9004` (frame `48-53`), sự kiện `eyes_closed` chỉ dài 6 frame (chớp mắt ngắn, đã bị cờ `su_kien_qua_ngan`) có 1 frame cuối `eye=open` nên bị gắn thêm cờ `su_kien_vs_frame` (`53-53`).
  - Ngoài ra, một cờ `su_kien_vs_frame` (như ca `cab_9004` đoạn `142-159` mắt nhắm thật nhưng nhãn ghi `eye=open`) chỉ là câu hỏi nghi vấn; khi kiểm thực tế trên `CAB-B01`, bắt buộc phải mở frame/video bằng `src/xem.py` để xác định là do người gán nhãn frame sai hay do đặt nhầm ranh giới sự kiện.
- **Cách đã xác nhận và xử lý:**
  - Đã dùng `src/xem.py` và đối chiếu trực tiếp `events.csv` với `dap_an_CAB-L01.csv` trên các ca biên (`cab_9001`–`cab_9004`), sau đó tinh chỉnh `todo3_dms_su_kien_vs_frame()`: chỉ kiểm tra `su_kien_vs_frame` trên các sự kiện đạt độ dài tối thiểu (`>= SO_FRAME_TOI_THIEU`) và xét khoảng `[min(start, end), max(start, end)]` khi kiểm tra độ phủ sự kiện. Nhờ vậy, số cờ DMS không khớp đáp án giảm về **0** mà vẫn giữ nguyên 100% recall các lỗi thật.
```[cite: 1, 2, 4, 6]

