"""Focused tests for TODO-1 consent checks and TODO-2 split/coverage checks."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import kiem_cabin as qc


class TodoOneConsentTest(unittest.TestCase):
    def setUp(self):
        qc.FLAGS.clear()

    def tearDown(self):
        qc.FLAGS.clear()

    def test_checks_real_consent_and_ignores_synthetic(self):
        def manifest(file, person_id, consent_id, source="real"):
            return {
                "file": file,
                "person_id": person_id,
                "consent_id": consent_id,
                "source": source,
            }

        valid = {
            "consent_id": "C4", "person_id": "P4", "muc_dich": "1", "du_lieu": "1",
            "thoi_han": "1", "rut_lai": "1", "lien_he": "1", "don_vi": "1",
            "nguoi_tick": "nguoi_tham_gia", "trang_thai": "hieu_luc",
        }
        withdrawn = dict(valid, consent_id="C5", person_id="P5", trang_thai="da_rut")
        incomplete = dict(valid, consent_id="C6", person_id="P6", du_lieu="0")
        wrong_person = dict(valid, consent_id="C7", person_id="P8", du_lieu="0")

        qc.todo1_hoso_phieu({
            "manifest": [
                manifest("no_id.mp4", "P1", ""),
                manifest("unknown.mp4", "P2", "MISSING"),
                manifest("wrong_person.mp4", "P7", "C7"),
                manifest("withdrawn.mp4", "P5", "C5"),
                manifest("incomplete.mp4", "P6", "C6"),
                manifest("valid.mp4", "P4", "C4"),
                manifest("synthetic.png", "SYN-1", "", "synth"),
            ],
            "phieu": {"C4": valid, "C5": withdrawn, "C6": incomplete, "C7": wrong_person},
        })

        rules_by_file = {}
        for item in qc.FLAGS:
            rules_by_file.setdefault(item["doi_tuong"], []).append(item["quy_tac"])
        self.assertEqual(rules_by_file["no_id.mp4"], ["thieu_phieu"])
        self.assertEqual(rules_by_file["unknown.mp4"], ["phieu_khong_ton_tai"])
        self.assertEqual(set(rules_by_file["wrong_person.mp4"]),
                         {"phieu_sai_nguoi", "phieu_khong_hop_le"})
        self.assertEqual(rules_by_file["withdrawn.mp4"], ["phieu_khong_hop_le"])
        self.assertEqual(rules_by_file["incomplete.mp4"], ["phieu_khong_hop_le"])
        self.assertNotIn("valid.mp4", rules_by_file)
        self.assertNotIn("synthetic.png", rules_by_file)

    def test_duplicate_manifest_row_does_not_duplicate_issue(self):
        row = {"file": "missing.mp4", "person_id": "P1", "consent_id": "", "source": "real"}
        qc.todo1_hoso_phieu({"manifest": [row, row], "phieu": {}})
        self.assertEqual(len(qc.FLAGS), 1)


class TodoTwoSplitAndCoverageTest(unittest.TestCase):
    def setUp(self):
        qc.FLAGS.clear()

    def tearDown(self):
        qc.FLAGS.clear()

    def test_reports_synthetic_test_person_leakage_and_low_coverage(self):
        qc.todo2_hoso_chia_tap_ma_tran({
            "manifest": [
                {"file": "real_train.mp4", "person_id": "P1", "source": "real", "light": "ngay"},
                {"file": "real_test.mp4", "person_id": "P1", "source": "real", "light": "ngay"},
                {"file": "other_train.mp4", "person_id": "P2", "source": "real", "light": "ngay"},
                {"file": "synthetic.png", "person_id": "SYN-1", "source": "synth", "light": "ngay"},
            ],
            "chia_tap": {
                "real_train.mp4": "train",
                "real_test.mp4": "test",
                "other_train.mp4": "train",
                "synthetic.png": "test",
            },
            "nguoi": {
                "P1": {"phu_kien": "kinh"},
                "P2": {"phu_kien": "kinh"},
            },
            "muc_tieu": {
                "muc_tieu_moi_o": 4,
                "hang": ["kinh"],
                "cot": ["ngay"],
            },
        })

        by_rule = {item["quy_tac"]: item for item in qc.FLAGS}
        self.assertEqual(set(by_rule), {"ro_ri_nguoi", "synth_trong_test", "o_thieu"})
        self.assertEqual(by_rule["ro_ri_nguoi"]["doi_tuong"], "P1")
        self.assertEqual(by_rule["synth_trong_test"]["doi_tuong"], "synthetic.png")
        self.assertEqual(by_rule["o_thieu"]["vi_tri"], "kinh|ngay")
        self.assertIn("3 clip thật", by_rule["o_thieu"]["chi_tiet"])

    def test_matrix_counts_only_real_unique_files_with_known_dimensions(self):
        qc.todo2_hoso_chia_tap_ma_tran({
            "manifest": [
                {"file": "a.mp4", "person_id": "P1", "source": "real", "light": "ngay"},
                {"file": "a.mp4", "person_id": "P1", "source": "real", "light": "ngay"},
                {"file": "synthetic.png", "person_id": "S1", "source": "synth", "light": "ngay"},
                {"file": "unknown.mp4", "person_id": "P2", "source": "real", "light": "unknown"},
            ],
            "chia_tap": {},
            "nguoi": {"P1": {"phu_kien": "kinh"}, "P2": {"phu_kien": "kinh"}},
            "muc_tieu": {
                "muc_tieu_moi_o": 2,
                "hang": ["kinh"],
                "cot": ["ngay"],
            },
        })
        self.assertEqual(len(qc.FLAGS), 1)
        self.assertEqual(qc.FLAGS[0]["quy_tac"], "o_thieu")
        self.assertIn("1 clip thật", qc.FLAGS[0]["chi_tiet"])

    def test_matrix_does_not_flag_a_cell_at_its_target(self):
        qc.todo2_hoso_chia_tap_ma_tran({
            "manifest": [
                {"file": "a.mp4", "person_id": "P1", "source": "real", "light": "ngay"},
                {"file": "b.mp4", "person_id": "P2", "source": "real", "light": "ngay"},
            ],
            "chia_tap": {},
            "nguoi": {
                "P1": {"phu_kien": "kinh"},
                "P2": {"phu_kien": "kinh"},
            },
            "muc_tieu": {
                "muc_tieu_moi_o": 2,
                "hang": ["kinh"],
                "cot": ["ngay"],
            },
        })
        self.assertEqual(qc.FLAGS, [])


if __name__ == "__main__":
    unittest.main()
