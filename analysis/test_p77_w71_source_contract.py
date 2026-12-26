"""Optional real-source contract for the W71 reconciliation court (no data committed).

To run on the held original bytes:
    EPISTEME_W71_ZIP="/path/to/Data.zip" EPISTEME_W71_XLSX="/path/to/workbook.xlsx" \
        python3 -m unittest test_p77_w71_source_contract -v
Without the paths these five tests are skipped.
"""
import os
import unittest

from p77_w71_workbook_source_reconciliation import audit


@unittest.skipUnless(os.environ.get('EPISTEME_W71_ZIP') and os.environ.get('EPISTEME_W71_XLSX'),
                     'Original Zenodo ZIP and author XLSX paths not supplied')
class W71OriginalSourceContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = audit(os.environ['EPISTEME_W71_ZIP'], os.environ['EPISTEME_W71_XLSX'])

    def test_geo_cell_reconciliation(self):
        geo = self.result['geo_reconciliation']
        self.assertEqual(geo['cells_compared'], 108)
        self.assertEqual(geo['cells_exact'], 105)
        self.assertEqual(geo['arm_tasks_compared'], 36)
        self.assertEqual(geo['arm_tasks_exact'], 35)
        self.assertEqual(len(geo['mismatches']), 1)
        m = geo['mismatches'][0]
        self.assertEqual((m['cancer'], m['arm'], m['query']), ('lung', 0, 'organ'))
        self.assertEqual(m['workbook'], {'precision': 0.0, 'recall': 0.0, 'f1': 0.0})
        self.assertAlmostEqual(m['recomputed']['precision'], 1.0)
        self.assertAlmostEqual(m['recomputed']['recall'], 33 / 285)
        self.assertAlmostEqual(m['recomputed']['f1'], 66 / 318)
        self.assertEqual(m['counts'], {'tp': 33, 'fp': 0, 'fn': 252})

    def test_biosample_gpt4_positive_control(self):
        bio = self.result['biosample_gpt4_reconciliation']
        self.assertEqual(bio['cells_compared'], 54)
        self.assertEqual(bio['cells_exact'], 49)
        self.assertEqual(bio['cells_inexact'], 5)
        self.assertEqual(bio['arm_tasks_exact'], 15)
        self.assertLess(max(m['max_abs_delta'] for m in bio['mismatches']), 0.0031)
        self.assertEqual({m['cancer'] for m in bio['mismatches']}, {'ovarian'})

    def test_biosample_appendix_c_fingerprint_matches(self):
        bio = self.result['appendix_c_fingerprint']['BioSample - GPT-4']
        self.assertTrue(all(c['consistent'] for c in bio['printed_checks'].values()))
        self.assertAlmostEqual(bio['F'], 27.682386100450653)
        self.assertAlmostEqual(bio['friedman'], 9.478260870, places=8)

    def test_geo_appendix_c_fingerprint_partial(self):
        geo = self.result['appendix_c_fingerprint']['geo-gpt4']
        self.assertFalse(geo['printed_checks']['F']['consistent'])
        self.assertFalse(geo['printed_checks']['p']['consistent'])
        for key in ('friedman', 'friedman_p', 'var_d1', 'var_d2',
                    'variance_ratio', 'variance_ratio_p_two_sided'):
            self.assertTrue(geo['printed_checks'][key]['consistent'], key)
        self.assertAlmostEqual(geo['F'], 2.740247265706394)
        self.assertAlmostEqual(geo['var_d1'], 0.112955091, places=8)
        self.assertAlmostEqual(geo['var_d2'], 0.375571595, places=8)
        self.assertFalse(geo['macro_recall_printed_checks'][1]['consistent'])
        self.assertTrue(geo['macro_recall_printed_checks'][0]['consistent'])
        self.assertTrue(geo['macro_recall_printed_checks'][2]['consistent'])

    def test_correction_sensitivity_does_not_recover_geo_F_p(self):
        blocks = self.result['correction_sensitivity']['blocks']
        self.assertAlmostEqual(blocks['recall']['after']['F'], 2.8555065242020063)
        self.assertAlmostEqual(blocks['precision']['after']['F'], 1.1038012182299513)
        self.assertAlmostEqual(blocks['f1']['after']['F'], 2.1562440135762473)
        self.assertFalse(any(block['matches_published_after'] for block in blocks.values()))


if __name__ == '__main__':
    unittest.main()
