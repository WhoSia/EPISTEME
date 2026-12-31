"""W74 tests: Ikeda et al. 2025 Table 4 multi-term convention court (A10)."""
import json
import os
import tempfile
import unittest
from pathlib import Path

import p77_w74_ikeda_table4_convention_court as w74

RECEIPT = Path(__file__).resolve().parent / "p77_w74_ikeda_table4_receipt.json"


class ConventionTests(unittest.TestCase):
    def test_category_five_way(self):
        self.assertEqual(w74.category("CVCL:1", "CVCL:1"), "correct_id")
        self.assertEqual(w74.category("CVCL:1", "CVCL:2"), "wrong_id")
        self.assertEqual(w74.category("CVCL:1", ""), "missed_id")
        self.assertEqual(w74.category("", ""), "correct_blank")
        self.assertEqual(w74.category("", "CVCL:9"), "unexpected_id")

    def test_multi_term_scores_as_wrong_raw_and_unmapped_not_unique(self):
        gold = {"A": {"mapping answer ID": "CVCL:1"}, "B": {"mapping answer ID": ""}}
        raw = {"A": "CVCL:2, CVCL:3", "B": "CVCL:9"}
        nu = {"A": "", "B": ""}
        self.assertEqual(w74.counts(gold, raw), {"wrong_id": 1, "unexpected_id": 1})
        self.assertEqual(w74.counts(gold, nu), {"missed_id": 1, "correct_blank": 1})

    def test_metrics_match_published_definitions(self):
        m = w74.metrics({"correct_id": 215, "wrong_id": 4, "unexpected_id": 19,
                         "correct_blank": 283, "missed_id": 79})
        self.assertEqual([str(m[k]) for k in ("accuracy", "coverage", "precision", "recall")],
                         ["0.903361", "0.721477", "0.781768", "0.937086"])
        self.assertEqual([str(w74.r3(m[k])) for k in ("accuracy", "coverage", "precision", "recall")],
                         ["0.903", "0.721", "0.782", "0.937"])

    def test_raw_convention_does_not_match_published_row(self):
        m = w74.metrics({"correct_id": 215, "wrong_id": 11, "unexpected_id": 22,
                         "correct_blank": 280, "missed_id": 72})
        self.assertEqual([str(w74.r3(m[k])) for k in ("accuracy", "coverage", "precision", "recall")],
                         ["0.867", "0.721", "0.795", "0.927"])

    def test_implied_integer_solution_is_unique(self):
        self.assertEqual(w74.implied_solutions(298, 302), [[215, 23, 283, 79]])

    def test_load_rejects_pin_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in w74.FILES:
                (Path(tmp) / (w74.PREFIX + name)).write_bytes(b"x")
            with self.assertRaises(ValueError):
                w74.load(tmp)


class ReceiptContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads(RECEIPT.read_text(encoding="utf-8"))

    def test_pins_and_totals(self):
        self.assertEqual(self.r["inputs"]["result_metasra.tsv"]["md5"], "1b06e0478a3014fa99991d7901c16db4")
        self.assertEqual(self.r["gold_totals"], {"cell_line_entries": 298, "non_cell_line_entries": 302, "total": 600})

    def test_only_not_unique_matches_table4(self):
        for block in ("metasra_not_unique_unmapped", "llm_assisted_final_output"):
            self.assertTrue(self.r[block]["match"], block)
        self.assertFalse(self.r["metasra_raw_multi_term_scored_as_cvcl"]["match"])

    def test_multi_term_rows(self):
        m = self.r["multi_term_rows"]
        self.assertEqual(m["n"], 10)
        self.assertEqual(m["by_raw_category"], {"wrong_id": 7, "unexpected_id": 3})
        self.assertIn("SAMN12723276", m["accessions"])

    def test_gap_register_moves_16_to_15(self):
        self.assertTrue(self.r["gap_change"].startswith("A10 closed"))
        self.assertIn("16 -> 15 = F7/A5/B3", self.r["gap_change"])
        self.assertEqual(self.r["gap_register"],
                         "15 = F7/A5/B3 (F01-F07, A02, A03, A04, A08, A12, B04, B05, B06)")
        self.assertEqual(self.r["implied_integer_solutions_metasra_row"], [[215, 23, 283, 79]])

    def test_author_awk_run_recorded(self):
        a = self.r["author_awk_run"]
        self.assertEqual(a["commit"], "2f2bc0b0bfd38729878e1e6dd47d88bb5ef392e8")
        self.assertEqual(a["metasra_not_unique"][0], 0.903361)
        self.assertEqual(a["metasra_raw"][0], 0.866935)

    def test_recomputation_matches_receipt_when_source_dir_given(self):
        directory = os.environ.get("EPISTEME_W74_DIR")
        if not directory:
            self.skipTest("EPISTEME_W74_DIR not set (Zenodo v1 files not present)")
        self.assertEqual(w74.build_receipt(directory), self.r)


if __name__ == "__main__":
    unittest.main()
