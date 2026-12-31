"""W75 tests: A12 ontology snapshot pin court and A02 GenCDE provenance re-check."""
import json
import unittest
from pathlib import Path

import p77_w75_a12_a02_provenance_court as w75

RECEIPT = Path(__file__).resolve().parent / "p77_w75_a12_a02_receipt.json"


class VerdictTests(unittest.TestCase):
    def test_a12_current_rows_open_narrowed(self):
        self.assertEqual(w75.a12_verdict(w75.ONTOLOGY_ROWS, False), "OPEN — NARROWED")

    def test_a12_published_run_date_with_exact_products_would_close(self):
        rows = [dict(r, exact_product=True) for r in w75.ONTOLOGY_ROWS]
        self.assertEqual(w75.a12_verdict(rows, True), "CLOSED — PINNED")

    def test_a12_missing_dated_artifact_is_irrecoverable(self):
        rows = [dict(r, dated_pre_cutoff=False) for r in w75.ONTOLOGY_ROWS]
        v = w75.a12_verdict(rows, False)
        self.assertTrue(v.startswith("IRRECOVERABLE_ARCHIVE_DRIFT"))
        self.assertIn("UBERON", v)

    def test_a02_verdict_rules(self):
        self.assertEqual(w75.a02_verdict(200, 0), "CLOSED — repository located")
        self.assertIn("NARROWED", w75.a02_verdict(404, 1))
        self.assertIn("author-only", w75.a02_verdict(404, 0))


class ReceiptContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads(RECEIPT.read_text(encoding="utf-8"))

    def test_receipt_matches_builder(self):
        self.assertEqual(w75.build_receipt(), self.r)

    def test_a12_rows_and_counts(self):
        a = self.r["a12"]
        self.assertEqual(a["cutoff"], "2025-02-24 = Zenodo v1 record 14881142 publication date (W51/W74 pins)")
        self.assertEqual(a["counts"], {"ontology_sources": 8, "dated_pre_cutoff": 8,
                                       "exact_product": 6, "rows_including_lexicon": 9})
        self.assertEqual([r["id"] for r in a["rows"]],
                         ["UBERON", "DOID", "EFO", "CVCL", "CL", "CHEBI", "UO", "ORDO", "LEXICON"])
        self.assertEqual(a["verdict"], "OPEN — NARROWED")
        self.assertFalse(a["irrecoverable_archive_drift"])
        self.assertFalse(a["run_date_published"])
        self.assertFalse(a["environment"]["pinned_fully"])

    def test_key_pins(self):
        rows = {r["id"]: r for r in self.r["a12"]["rows"]}
        self.assertEqual(rows["CVCL"]["checksum"], "md5:e6328a19442862668ac639f464aee0b0")
        self.assertIn("14527217", rows["CVCL"]["url"])
        self.assertEqual(rows["UBERON"]["date"], "2025-01-15")
        self.assertEqual(rows["EFO"]["date"], "2025-02-17")
        self.assertIn("v2025-02-13", rows["CL"]["url"])
        self.assertIn("v2025-02-03", rows["DOID"]["url"])
        self.assertIn("/244/", rows["CHEBI"]["url"])
        self.assertFalse(rows["UBERON"]["exact_product"])
        self.assertFalse(rows["ORDO"]["exact_product"])
        self.assertTrue(rows["UO"]["exact_product"])
        self.assertIn("e0c99283", self.r["a12"]["code_pins"]["fork"])
        self.assertIn("2126fb67539df419ddac5fceb3b0a6793b0ec1f5", self.r["a12"]["code_pins"]["fork_swh_snapshot"])

    def test_a02_checks_and_no_gap_change(self):
        a = self.r["a02"]
        self.assertTrue(a["verdict"].startswith("OPEN — author-only"))
        checks = {c["check"]: c for c in a["checks"]}
        self.assertEqual(checks["github_api_repo"]["http"], 404)
        self.assertEqual(checks["zenodo_search"]["total"], 0)
        self.assertEqual(checks["wayback_cdx"]["rows"], 0)
        self.assertEqual(checks["github_org"]["public_repos"], 7)
        self.assertFalse(checks["github_org"]["gencde_present"])
        self.assertIn("UNVERIFIED", checks["software_heritage"]["status"])
        self.assertEqual(checks["successor_repo"]["prompt_or_gencde_eval_files"], 0)
        self.assertEqual(self.r["gap_change"], "none")
        self.assertEqual(self.r["gap_register"],
                         "15 = F7/A5/B3 (F01-F07, A02, A03, A04, A08, A12, B04, B05, B06)")

    def test_not_executed_guards(self):
        ne = " ".join(self.r["not_executed"])
        for word in ("download", "email", "login", "rerun"):
            self.assertIn(word, ne)


if __name__ == "__main__":
    unittest.main()
