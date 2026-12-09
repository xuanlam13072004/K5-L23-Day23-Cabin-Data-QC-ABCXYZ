"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict
from itertools import combinations

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    cac_o_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    da_bao = set()

    def bao_mot_lan(r, quy_tac, chi_tiet):
        khoa = (r["file"], quy_tac)
        if khoa not in da_bao:
            flag("hoso", r["file"], "consent_id", quy_tac, "cao", "Ô 2", chi_tiet)
            da_bao.add(khoa)

    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        consent_id = r["consent_id"].strip()
        if not consent_id:
            bao_mot_lan(r, "thieu_phieu", "Manifest không có consent_id")
            continue

        phieu = L["phieu"].get(consent_id)
        if phieu is None:
            bao_mot_lan(r, "phieu_khong_ton_tai", f"Không tìm thấy consent_id={consent_id}")
            continue

        if phieu["person_id"] != r["person_id"]:
            bao_mot_lan(
                r, "phieu_sai_nguoi",
                f"consent_id={consent_id} thuộc {phieu['person_id']}, manifest ghi {r['person_id']}"
            )

        thieu_tick = [cot for cot in cac_o_tick if phieu[cot].strip() != "1"]
        if thieu_tick or phieu["nguoi_tick"] != "nguoi_tham_gia" or phieu["trang_thai"] == "da_rut":
            ly_do = []
            if thieu_tick:
                ly_do.append("tick không hợp lệ: " + ",".join(thieu_tick))
            if phieu["nguoi_tick"] != "nguoi_tham_gia":
                ly_do.append(f"nguoi_tick={phieu['nguoi_tick']}")
            if phieu["trang_thai"] == "da_rut":
                ly_do.append("trang_thai=da_rut")
            bao_mot_lan(r, "phieu_khong_hop_le", f"consent_id={consent_id}; " + "; ".join(ly_do))

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    manifest_theo_file = {r["file"]: r for r in L["manifest"]}
    split_theo_nguoi = defaultdict(lambda: defaultdict(list))

    for ten_file, split in L["chia_tap"].items():
        r = manifest_theo_file.get(ten_file)
        if r is None:
            continue
        if r["source"] == "synth" and split == "test":
            flag("hoso", ten_file, "split", "synth_trong_test", "cao", "Ô 1",
                 "Dữ liệu synthetic nằm trong tập test")
        split_theo_nguoi[r["person_id"]][split].append(ten_file)

    for person_id, cac_split in split_theo_nguoi.items():
        if "train" in cac_split and "test" in cac_split:
            files = cac_split["train"] + cac_split["test"]
            flag("hoso", person_id, "split", "ro_ri_nguoi", "cao", "Ô 1",
                 "person_id xuất hiện ở cả train và test: " + ", ".join(sorted(files)))

    muc_tieu = L["muc_tieu"]["muc_tieu_moi_o"]
    phu_kien = L["muc_tieu"]["hang"]
    lights = L["muc_tieu"]["cot"]
    dem = Counter()
    files_da_dem = set()
    for r in L["manifest"]:
        ten_file = r["file"]
        if r["source"] != "real" or ten_file in files_da_dem:
            continue
        person = L["nguoi"].get(r["person_id"])
        if person is None:
            continue
        o = (person["phu_kien"], r["light"])
        if o in {(p, light) for p in phu_kien for light in lights}:
            dem[o] += 1
            files_da_dem.add(ten_file)

    for p in phu_kien:
        for light in lights:
            so_clip = dem[(p, light)]
            if so_clip < muc_tieu:
                flag("hoso", "ma_tran", f"{p}|{light}", "o_thieu", "cao", "Ô 3",
                     f"{so_clip} clip thật; mục tiêu tối thiểu {muc_tieu}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame."""
    for clip, frows in L["frames"].items():
        if not frows:
            continue

        for col, hop_le in GIA_TRI.items():
            bad_frames = [int(r["frame"]) for r in frows if r.get(col, "") not in hop_le]
            for a, b in gop_frame(bad_frames):
                flag("dms", clip, f"{a}-{b}", "gia_tri_khong_hop_le", "tb", "DMS",
                     f"{col} ngoài GIA_TRI ở frame {a}-{b}")

        by_frame = {int(r["frame"]): r for r in frows}
        evs = L["events"].get(clip, [])

        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                continue
            seg_rows = [by_frame[f] for f in range(s, t + 1) if f in by_frame]
            if not seg_rows:
                continue

            if ten == "eyes_closed":
                open_frames = [int(r["frame"]) for r in seg_rows if r.get("eye") == "open"]
                for a, b in gop_frame(open_frames):
                    flag("dms", clip, f"{a}-{b}", "su_kien_vs_frame", "cao", "DMS",
                         f"sự kiện eyes_closed ({s}-{t}) có frame eye=open")
            elif ten == "yawn":
                cnt = sum(1 for r in seg_rows if r.get("mouth") == "yawn")
                if cnt < 0.5 * len(seg_rows):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"sự kiện yawn ({s}-{t}) chỉ có {cnt}/{len(seg_rows)} frame mouth=yawn")
            elif ten == "phone":
                cnt = sum(1 for r in seg_rows if r.get("gaze") == "phone")
                if cnt < 0.5 * len(seg_rows):
                    flag("dms", clip, f"{s}-{t}", "su_kien_vs_frame", "cao", "DMS",
                         f"sự kiện phone ({s}-{t}) chỉ có {cnt}/{len(seg_rows)} frame gaze=phone")

        checks = [
            ("eyes_closed", "eye", "closed", SO_FRAME_TOI_THIEU["eyes_closed"]),
            ("yawn", "mouth", "yawn", SO_FRAME_TOI_THIEU["yawn"]),
            ("phone", "gaze", "phone", SO_FRAME_TOI_THIEU["phone"]),
        ]
        for ev_name, col, target_val, min_len in checks:
            mask = [r.get(col) == target_val for r in frows]
            for idx_s, idx_e in runs(mask):
                f_s, f_e = int(frows[idx_s]["frame"]), int(frows[idx_e]["frame"])
                do_dai = f_e - f_s + 1
                if do_dai < min_len:
                    continue
                duoc_phu = False
                for e in evs:
                    if e["event"] != ev_name:
                        continue
                    es_raw, et_raw = int(e["start"]), int(e["end"])
                    es, et = min(es_raw, et_raw), max(es_raw, et_raw)
                    ov_s, ov_e = max(f_s, es), min(f_e, et)
                    if ov_e >= ov_s and (ov_e - ov_s + 1) >= 0.5 * do_dai:
                        duoc_phu = True
                        break
                if not duoc_phu:
                    flag("dms", clip, f"{f_s}-{f_e}", "frame_thieu_su_kien", "cao", "DMS",
                         f"đoạn {col}={target_val} dài {do_dai} frame thiếu sự kiện {ev_name}")

        same_type = defaultdict(list)
        for e in evs:
            s, t = int(e["start"]), int(e["end"])
            if t >= s:
                same_type[e["event"]].append((s, t, e.get("row", "")))
        for ev_name, items in same_type.items():
            items.sort()
            for i in range(len(items)):
                for j in range(i + 1, len(items)):
                    s1, t1, r1 = items[i]
                    s2, t2, r2 = items[j]
                    ov_s, ov_e = max(s1, s2), min(t1, t2)
                    if ov_e >= ov_s:
                        flag("dms", clip, f"{ov_s}-{ov_e}", "chong_lan", "tb", "DMS",
                             f"sự kiện {ev_name} chồng lấn (dòng {r1}, {r2})")
                             
def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, rows in L["frames"].items():
        nhan = {int(r["frame"]): r["eye"] for r in rows}
        thap = defaultdict(set)                      # frame -> các mắt có EAR quá thấp
        for mat in ("mattrai", "matphai"):
            ear = {f: ear_mat(diem_dung_duoc(L, clip, f), mat) for f in nhan}
            mo = [e for f, e in ear.items() if nhan[f] == "open" and e is not None]
            if not mo:
                continue
            nguong = statistics.median(mo) * 0.45     # ngưỡng theo từng clip, từng mắt
            for f, e in ear.items():
                if nhan[f] == "open" and e is not None and e < nguong:
                    thap[f].add(mat)
        for a, b in gop_frame(thap):
            if b - a + 1 >= 5:
                mat = "/".join(sorted({m for f in range(a, b + 1) for m in thap[f]}))
                flag("dms", clip, f"{a}-{b}", "ear_vs_nhan", "cao", "Bài 3",
                     f"EAR {mat} < 45% mức mở mà eye=open: nhãn sai hay điểm lóa kính?")

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    for clip, rows in L["frames"].items():
        loi = defaultdict(list)                       # mã quy tắc -> frame
        for r in rows:
            f = int(r["frame"])
            pts = L["diem"][(clip, f)]
            dem = Counter(int(p["point_id"]) for p in pts)
            if any(n > 1 for n in dem.values()):
                loi["trung_point_id"].append(f)
            co = {int(p["point_id"]) for p in pts}
            for sk, ps in SKELETON.items():
                if not co & set(ps):                  # không dòng nào của skeleton
                    loi["thieu_skeleton"].append(f)
                    break
            if any(p["occluded"] == "1" and p["outside"] == "1" for p in pts):
                loi["occ_va_out"].append(f)
            d = diem_dung_duoc(L, clip, f)
            def x_tb(ids):                           # trung bình x, None nếu thiếu hết
                xs = [d[p][0] for p in ids if p in d]
                return statistics.mean(xs) if xs else None
            for trai, phai in ((range(14, 22), range(22, 30)),
                               (range(0, 5), range(5, 10))):
                xt, xp = x_tb(trai), x_tb(phai)
                if xt is not None and xp is not None and xt >= xp:
                    loi["dao_trai_phai"].append(f)   # trái/phải tính theo ảnh: x trái < x phải
        for quy_tac, fr in loi.items():
            for a, b in gop_frame(fr):
                flag("dms", clip, f"{a}-{b}", quy_tac, "cao", "Bài 3",
                     f"{quy_tac}: {b - a + 1} frame")

def diem_trong_polygon(x, y, polygon):
    """Kiểm điểm trong polygon COCO, tính cả đường biên."""
    if len(polygon) < 6:
        return False
    vertices = list(zip(polygon[::2], polygon[1::2]))
    inside = False
    x1, y1 = vertices[-1]
    for x2, y2 in vertices:
        if min(x1, x2) <= x <= max(x1, x2) and min(y1, y2) <= y <= max(y1, y2):
            cross = (x - x1) * (y2 - y1) - (y - y1) * (x2 - x1)
            if math.isclose(cross, 0, abs_tol=1e-9):
                return True
        if (y1 > y) != (y2 > y):
            x_at_y = x1 + (x2 - x1) * (y - y1) / (y2 - y1)
            if x < x_at_y:
                inside = not inside
        x1, y1 = x2, y2
    return inside


def pixel_mat_na(polygons, width, height):
    """Lấy tập pixel có tâm nằm trong ít nhất một polygon của mặt nạ."""
    pixels = set()
    for polygon in polygons:
        if len(polygon) < 6:
            continue
        xs, ys = polygon[::2], polygon[1::2]
        left = max(0, math.ceil(min(xs) - 0.5))
        right = min(width - 1, math.floor(max(xs) - 0.5))
        top = max(0, math.ceil(min(ys) - 0.5))
        bottom = min(height - 1, math.floor(max(ys) - 0.5))
        pixels.update(
            y * width + x
            for y in range(top, bottom + 1)
            for x in range(left, right + 1)
            if diem_trong_polygon(x + 0.5, y + 0.5, polygon)
        )
    return pixels


def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    Diện tích được tính theo số tâm pixel nằm trong các polygon của mặt nạ.
    """
    ten_lop = L["ten_lop"]
    images = {image["id"]: image for image in L["coco"]["images"]}
    for image_id, annotations in L["anh"].items():
        seatbelts = [a for a in annotations if ten_lop[a["category_id"]] == "seatbelt"]
        diagonal_by_seat = defaultdict(list)
        for seatbelt in seatbelts:
            attributes = seatbelt.get("attributes", {})
            if attributes.get("part") == "diagonal" and attributes.get("seat"):
                diagonal_by_seat[attributes["seat"]].append(seatbelt)
        for ann in annotations:
            if ten_lop[ann["category_id"]] != "person":
                continue
            attributes = ann.get("attributes", {})
            seat = attributes.get("seat")
            diagonals = diagonal_by_seat.get(seat, [])
            if attributes.get("belt") == "fastened" and seat and not diagonals:
                flag("oms", image_id, f"ann={ann['id']}", "thieu_mat_na",
                     "cao", "Bài 2", f"Ghế {seat}: belt=fastened nhưng thiếu mặt nạ diagonal")

            pose = L["pose"].get(ann["id"], {})
            wrists = {}
            for point_id in (10, 11):
                point = pose.get(point_id, {})
                if (point.get("x") and point.get("y")
                        and point["occluded"] == point["outside"] == "0"):
                    wrists[point_id] = (float(point["x"]), float(point["y"]))

            for mask in diagonals:
                covered = [
                    f"{point_id} ({x:g}, {y:g})" for point_id, (x, y) in wrists.items()
                    if any(diem_trong_polygon(x, y, poly) for poly in mask["segmentation"])
                ]
                if covered:
                    flag("oms", image_id, f"ann={mask['id']};{ann['id']}", "mat_na_phu_tay",
                         "cao", "Bài 2", f"Ghế {seat}: polygon dây chéo phủ cổ tay " + ", ".join(covered))

        if len(seatbelts) < 2:
            continue
        image = images[image_id]
        masks = [
            (a["id"], pixel_mat_na(a["segmentation"], image["width"], image["height"]))
            for a in seatbelts
        ]
        for (first_id, first), (second_id, second) in combinations(masks, 2):
            smaller = min(len(first), len(second))
            overlap = len(first & second)
            if overlap * 10 > smaller * 3:
                flag("oms", image_id, f"ann={first_id};{second_id}", "mat_na_trung",
                     "cao", "Bài 2", f"Phần giao {overlap}/{smaller} pixel ({overlap/smaller:.1%})")

def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    for image_id, annotations in L["anh"].items():
        for ann in annotations:
            if L["ten_lop"][ann["category_id"]] != "person":
                continue

            ann_id = ann["id"]
            pose = L["pose"].get(ann_id, {})
            if not pose:
                flag("oms", image_id, f"ann={ann_id}", "thieu_pose",
                     "cao", "Bài 4", "Person thiếu toàn bộ skeleton")
                continue

            conflicts = [
                str(point) for point, row in pose.items()
                if row["occluded"] == "1" and row["outside"] == "1"
            ]
            if conflicts:
                flag("oms", image_id, f"ann={ann_id}", "pose_occ_out",
                     "cao", "Bài 4",
                     "Điểm vừa Occluded vừa Outside: " + ", ".join(conflicts))

            visible = {
                point for point, row in pose.items()
                if row["x"] and row["y"] and row["occluded"] == row["outside"] == "0"
            }
            has_head = bool(visible.intersection(MOC_DAU))
            has_scope = any(row["scope"] == "UNCERTAIN_SCOPE" for row in pose.values())

            if len(visible) < NGUONG_POSE_VISIBLE and has_head and not has_scope:
                flag("oms", image_id, f"ann={ann_id}", "pose_thieu_scope",
                     "cao", "Bài 4", f"{len(visible)} điểm Visible, thiếu UNCERTAIN_SCOPE")

            reversed_pairs = []
            for right_id, left_id in ((6, 7), (12, 13)):
                right = pose.get(right_id, {})
                left = pose.get(left_id, {})
                if not right.get("x") or not left.get("x"):
                    continue
                if right["outside"] == "1" or left["outside"] == "1":
                    continue
                if float(left["x"]) >= float(right["x"]):
                    reversed_pairs.append(f"x({left_id})={left['x']} >= x({right_id})={right['x']}")

            if reversed_pairs:
                flag("oms", image_id, f"ann={ann_id}", "pose_dao_lr",
                     "cao", "Bài 4", "Sai thứ tự trái/phải: " + ", ".join(reversed_pairs))

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
