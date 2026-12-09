# Hướng dẫn chạy và tích hợp phần Người 4

## Yêu cầu

- Python 3.10 trở lên.
- Cài các dependency đã khai báo trong `requirements.txt` từ thư mục gốc repository:

```powershell
python -m pip install -r requirements.txt
```

## Đầu vào CAB-B01

Không chỉnh sửa các tệp đầu vào. TODO-1/2 đọc:

- `lo/CAB-B01/hoso/manifest.csv`
- `lo/CAB-B01/hoso/phieu_dong_y.csv`
- `lo/CAB-B01/hoso/nguoi_tham_gia.csv`
- `lo/CAB-B01/hoso/chia_tap.csv`
- `lo/CAB-B01/hoso/muc_tieu.json`

Chương trình cũng nạp các bảng DMS/OMS để các checker còn lại trong `src/kiem_cabin.py` chạy như trước.

## Chạy kiểm tra CAB-B01

Từ thư mục gốc:

```powershell
python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
```

Report có header `phan,doi_tuong,vi_tri,quy_tac,muc,bai,chi_tiet`. Trên dữ liệu hiện có, lần chạy bàn giao sinh 47 cờ (27 hồ sơ, 8 DMS, 12 OMS), tất cả mức `cao`.

Nếu Windows PowerShell báo lỗi mã hóa khi in tiếng Việt:

```powershell
$env:PYTHONUTF8 = '1'
python src/kiem_cabin.py lo/CAB-B01 --out ket-qua/report_CAB-B01.csv
```

## Chạy test

Test riêng TODO-1/2:

```powershell
python -m unittest tests.test_todo12 -v
```

Toàn bộ test hiện có:

```powershell
python -m unittest discover -s tests -v
```

Kiểm tra cú pháp:

```powershell
python -m py_compile src/kiem_cabin.py tests/test_todo12.py
```

## Đầu ra và tích hợp an toàn

- `ket-qua/report_CAB-B01.csv`: đầu ra do script sinh.
- `ket-qua/issue_list.csv`: giữ nguyên issue cũ và nối 24 issue `I-N4-*`. Khi tích hợp vào một nhánh có issue mới hơn, chỉ ghép các dòng `I-N4-*` chưa tồn tại; không thay toàn bộ file bằng bản trong gói.
- `report/team/2A202603349_NguyenTuanMinh.md`: báo cáo cá nhân Người 4.
- `tests/test_todo12.py`: test riêng TODO-1/2.
- `src/kiem_cabin.py` tiếp tục cần `src/cabin_chuan.py`; bản trong gói là bản tham chiếu không chỉnh sửa. Không thay các hàm TODO-3 đến TODO-7.

Không thay thế `report/team/group_report.md`, báo cáo cá nhân của thành viên khác hoặc dữ liệu `lo/CAB-B01/hoso/`. Cần kiểm ảnh/video thủ công cho cờ DMS/OMS trước khi đưa ra quyết định chất lượng lô.
