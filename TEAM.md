# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: ABCXYZ (K5-L23-Day23-Cabin-Data-QC-ABCXYZ)
- Level/lớp: Khóa V · Level 2 
- URL fork public: https://github.com/xuanlam13072004/K5-L23-Day23-Cabin-Data-QC-ABCXYZ

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202604059 | Lê Quang Vinh | Người 1 · TODO-3 (đối chiếu sự kiện và nhãn frame DMS), tích hợp script `kiem_cabin.py`, chấm thử `CAB-L01` và sinh report cuối `CAB-B01` | Nguyễn Bình Anh |
| 2A202604063 | Nguyễn Bình Anh | Người 2 · TODO-4/5 (EAR và landmark DMS), viết `prompt_ai.md` và ghi kết quả thử 5 ca sai, 5 ca đúng | Lê Quang Vinh |
| 2A202604051 | Nguyễn Xuân Lam | Người 3 · TODO-6/7 (mặt nạ dây an toàn và pose OMS), điều phối kiểm toàn bộ cờ OMS mức `cao` và tổng hợp `issue_list.csv` | Nguyễn Tuấn Minh |
| 2A202603349 | Nguyễn Tuấn Minh | Người 4 · TODO-1/2 (phiếu đồng ý, chia tập và ma trận phủ), tổng hợp Ô 4 và điều phối nhóm thống nhất quyết định lô | Nguyễn Xuân Lam |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Lê Quang Vinh (Người 1) | `src/kiem_cabin.py` đã tích hợp đủ `TODO-1` đến `TODO-7`, chấm `luyen/CAB-L01` đạt recall 100.0% (26/26), precision 89.7% (40/40 điểm bắt buộc) và xuất `ket-qua/report_CAB-B01.csv` |
| Đối chiếu cờ DMS, OMS và hồ sơ | Nguyễn Bình Anh (Người 2) & Nguyễn Xuân Lam (Người 3) | `ket-qua/prompt_ai.md` (5 ca sai, 5 ca đúng), kiểm tra toàn bộ cờ OMS mức `cao` và tổng hợp `ket-qua/issue_list.csv` |
| Tổng hợp Ô 4 và quyết định lô | Nguyễn Tuấn Minh (Người 4) & cả nhóm | `report/team/group_report.md` (đầy đủ 4 mục đánh giá chất lượng lô `CAB-B01` và chốt trạng thái `Rework` kèm danh sách mã issue) |
| Soát fork và hồ sơ nộp | Lê Quang Vinh (Người 1) & Nguyễn Tuấn Minh (Người 4) | Repo fork public cập nhật đầy đủ `src/kiem_cabin.py`, `ket-qua/report_CAB-B01.csv`, `ket-qua/issue_list.csv`, `report/team/group_report.md` và 4 báo cáo cá nhân trong `report/team/` |
