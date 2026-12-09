# Báo cáo cá nhân · Day 23

| Thông tin | Nội dung |
| --- | --- |
| Họ và tên | Nguyễn Xuân Lam |
| MSSV | 2A202604051 |
| Tên nhóm | Điền theo `TEAM.md` khi nhóm chốt tên |
| Vai trò | Thành viên 3, phụ trách OMS |

## Phần việc và bằng chứng

- **TODO-6 — Mặt nạ dây an toàn.** Em phụ trách kiểm người có nhãn `belt=fastened` nhưng thiếu mặt nạ dây chéo cùng ghế, kiểm polygon dây phủ cổ tay Visible, và phát hiện hai mặt nạ có phần giao vượt 30% diện tích mặt nạ nhỏ hơn. Trên `CAB-L01`, ảnh 8 sinh cờ `thieu_mat_na` và ảnh 9 sinh cờ `mat_na_phu_tay`. Ca thử có phần giao đúng 30% được giữ nguyên, ca 40% sinh cờ `mat_na_trung`.
- **TODO-7 — Pose.** Em phụ trách kiểm thiếu toàn bộ skeleton, điểm vừa Occluded vừa Outside, thiếu `UNCERTAIN_SCOPE` khi còn mốc đầu và có dưới 6 điểm Visible, và đảo thứ tự trái/phải ở vai và hông. Trên `CAB-L01`, ảnh 10 sinh cờ `pose_dao_lr`, ảnh 11 khoanh tay hợp lệ và ảnh 12 sinh cờ `pose_thieu_scope`. Hai nhóm quy tắc được triển khai trong [src/kiem_cabin.py](../../src/kiem_cabin.py).
- **Kiểm tay `CAB-B01`.** Em tổng hợp 12 cờ OMS mức `cao` từ report ở thời điểm kiểm, kèm ID ảnh, ID annotation, tọa độ và việc cần xử lý. Ví dụ, `I-005` ghi nhận hai polygon dây ngang ở ghế S1 của ảnh 19 giao `1791/1952` pixel (91,8%). Ảnh gốc chỉ có một dây ngang tại vị trí này. Kết quả được ghi trong [issue list](../../ket-qua/issue_list.csv).

## Điều rút ra

Ở `I-011`, script báo `thieu_mat_na` cho ảnh 33, `ann=219`, vì người ở S5 có nhãn `belt=fastened` nhưng thiếu polygon dây chéo. Khi đối chiếu ảnh, em thấy một vật che phần ngực quanh vùng `x=260–380, y=206–330`, nên ảnh thiếu căn cứ xác nhận dây đã thắt. Em ghi việc cần làm là đổi `belt` sang `unknown`. Với các cờ thiếu mặt nạ, em sẽ đối chiếu ảnh và kiểm nhãn `seat`, `belt` trước khi đề xuất bổ sung polygon. [Ảnh 33](../../lo/CAB-B01/oms/anh/oms_0033.jpg)
