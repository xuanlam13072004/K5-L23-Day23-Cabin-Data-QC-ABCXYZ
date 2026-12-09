# Báo cáo cá nhân · Day 23 Cabin Data QC

| Thông tin | Nội dung |
| --- | --- |
| MSSV | 2A202603349 |
| Họ và tên | Nguyễn Tuấn Minh |
| Nhóm | Theo `TEAM.md` (tên nhóm chưa được điền trong bản hiện tại) |
| Phần việc | Người 4 · TODO-1 và TODO-2 |

## Phần việc và bằng chứng

- **TODO-1 — kiểm tra phiếu đồng ý.** Trong `src/kiem_cabin.py`, `todo1_hoso_phieu()` bỏ qua dữ liệu `source=synth`; với dữ liệu thật, kiểm tra consent_id có/không tồn tại, đối chiếu `person_id`, sáu ô tick, người tick và trạng thái rút. Lỗi được ghi theo tên file manifest và mã quy tắc của project. `main()` không gọi checker thiếu phiếu cũ nữa để tránh cờ trùng, đúng yêu cầu README.
- **TODO-2 — chia tập và độ phủ.** `todo2_hoso_chia_tap_ma_tran()` gắn cờ synthetic ở test, người có clip ở cả train và test, và ô độ phủ dưới mục tiêu. Ma trận chỉ đếm file thật duy nhất, lấy phụ kiện từ `nguoi_tham_gia.csv` và mục tiêu/chiều ma trận từ `muc_tieu.json`.
- **Kiểm thử riêng:** `tests/test_todo12.py` có 4 test, gồm phiếu hợp lệ/thiếu/sai người/không hợp lệ, bỏ qua synthetic, khử cờ lặp, lỗi split và ma trận thiếu.
- **Issue list:** giữ nguyên 18 dòng ban đầu và nối 24 issue TODO-1/2 có khóa dòng/tệp và bằng chứng từ các bảng hồ sơ. Tổng sau cập nhật: 42 issue; kiểm tra không có dòng trùng theo nội dung issue.
- **Tệp đầu ra:** `ket-qua/report_CAB-B01.csv` được sinh từ lệnh chạy trên CAB-B01 thực tế. Không sửa dữ liệu đầu vào hay báo cáo nhóm.

## Kết quả chạy thực tế

- Manifest: 354 dòng, gồm 300 dòng `real` và 54 dòng `synth`.
- Report CAB-B01: **47 cờ**, tất cả mức `cao`: hồ sơ 27, DMS 8, OMS 12.
- TODO-1: `thieu_phieu` 2; `phieu_khong_ton_tai` 0; `phieu_sai_nguoi` 1; `phieu_khong_hop_le` 14.
- TODO-2: `synth_trong_test` 3; `ro_ri_nguoi` 1; `o_thieu` 3.
- Mục tiêu ma trận là 10 clip thật/ô. Các ô thiếu là `khau_trang|dem_ir` (7), `khau_trang|nang_gat` (0) và `khau_trang|ham` (8). Không thêm dữ liệu tổng hợp để bù số.
- `issue_list.csv`: 42 dòng issue sau khi nối; không có nhóm issue trùng. Các issue TODO-1/2 được đối chiếu trực tiếp với manifest, phiếu đồng ý, chia tập, người tham gia và mục tiêu.

## Kiểm thử

- Biên dịch cú pháp: `python -m py_compile src/kiem_cabin.py tests/test_todo12.py` — đạt.
- Test riêng TODO-1/2: 5/5 đạt.
- Toàn bộ test project: 13/13 đạt.
- Chạy CAB-B01: thành công, sinh đúng header report `phan,doi_tuong,vi_tri,quy_tac,muc,bai,chi_tiet`.
- Kiểm tra report: 0 nhóm dòng trùng theo toàn bộ trường cờ.

## Bảo toàn phạm vi và vấn đề còn lại

`todo3` đến `todo7`, các hàm checker khác và `report/team/group_report.md` được giữ nguyên. Thay đổi duy nhất ngoài thân hai hàm TODO-1/2 là bỏ lời gọi `hoso_thieu_phieu_co_ban` trong `main()` theo README. `ket-qua/issue_list.csv` chỉ được nối thêm các dòng mã `I-N4-*`; 18 dòng có trước vẫn được giữ nguyên. Không sửa dữ liệu trong `lo/CAB-B01/hoso/`.

Các cờ trong report DMS/OMS là kết quả chạy máy, không phải toàn bộ đã được tôi kiểm ảnh/video thủ công. Report nhóm cần tiếp tục được người phụ trách kiểm tay và cập nhật theo quy trình; không tự sửa `group_report.md`. Ba ô ma trận đang thiếu và lỗi phiếu/split cần được xử lý trước khi quyết định dùng lô. Trên Windows, nếu terminal không dùng UTF-8 và lỗi in tiếng Việt, chạy với `$env:PYTHONUTF8 = '1'`.

## Kết luận

TODO-1 và TODO-2 đã triển khai theo schema và yêu cầu có trong project; test riêng, toàn bộ test hiện có và chạy CAB-B01 đều đạt. Những phát hiện về hồ sơ và chia tập đã được ghi riêng trong issue list, không thay thế quyết định kiểm duyệt dữ liệu của nhóm.
