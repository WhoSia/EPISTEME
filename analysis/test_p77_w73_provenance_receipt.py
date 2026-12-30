"""W73 receipt invariants: B04-B06 provenance check closes no gap and claims no bytes."""
import json
import unittest
from pathlib import Path

RECEIPT = Path(__file__).resolve().parent.parent / 'evidence' / 'p77_w73_b04_b06_provenance_check_20261231.json'


class W73Receipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads(RECEIPT.read_text(encoding='utf-8'))

    def test_items_and_order(self):
        self.assertEqual([c['item'] for c in self.r['checks']], ['B04', 'B05', 'B06'])

    def test_no_bytes_claimed(self):
        for c in self.r['checks']:
            self.assertIsNone(c['bytes'])
            self.assertIsNone(c['sha256'])
            self.assertIn('UNRESOLVED', c['status'])

    def test_gap_register_unchanged(self):
        self.assertEqual(self.r['gap_change'], 'none')
        self.assertTrue(self.r['gap_register'].startswith('16 = F7/A6/B3'))

    def test_report_gives_no_version(self):
        rs = self.r['report_statement']
        self.assertFalse(rs['version_or_date_given'])
        self.assertFalse(rs['csv_file_names_given'])
        self.assertEqual(len(rs['datasets_cited']), 3)

    def test_no_contact_or_login(self):
        ne = ' '.join(self.r['not_executed'])
        for word in ('email', 'login', 'A08'):
            self.assertIn(word, ne)


if __name__ == '__main__':
    unittest.main()
