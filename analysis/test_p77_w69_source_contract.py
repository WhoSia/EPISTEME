"""Optional real-source contract for the W69 clean-clone rerun (no data committed).

To run on the held original bytes:
    EPISTEME_W69_ZIP="/path/to/Data.zip" EPISTEME_W69_XLSX="/path/to/workbook.xlsx" \
        python3 -m unittest test_p77_w69_source_contract -v
Without the paths these four tests are skipped.
"""
import os
import unittest
from p77_w67_subject_grain_court import audit as grain_audit
from p77_w68_label_rule_replay import audit as label_audit
from p77_w68_zero_support_statistics import audit as zero_audit
from p77_w69_geo_metric_rival_court import audit as rival_audit


@unittest.skipUnless(os.environ.get('EPISTEME_W69_ZIP') and os.environ.get('EPISTEME_W69_XLSX'),
                     'Original Zenodo ZIP and author XLSX paths not supplied')
class W69OriginalSourceContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        z, x = os.environ['EPISTEME_W69_ZIP'], os.environ['EPISTEME_W69_XLSX']
        cls.grain = grain_audit(z)
        cls.labels = label_audit(z)
        cls.zero = zero_audit(z, x)
        cls.rival = rival_audit(x)

    def test_w67_subject_grain(self):
        g = self.grain
        self.assertEqual(g['released_source_record_positions'], 2400)
        self.assertEqual(g['distinct_canonical_source_json_objects'], 2309)
        self.assertEqual(g['repeated_canonical_source_object_positions'], 91)
        self.assertEqual(set(g['between_cancer_canonical_json_intersections'].values()), {0})

    def test_w68_label_replay(self):
        c = self.labels['cohorts']
        got = {k: c[k]['paper_substring']['matches'] for k in
               ('biosample_liver', 'biosample_lung', 'biosample_ovarian', 'geo_lung', 'geo_ovarian')}
        self.assertEqual(got, {'biosample_liver': 700, 'biosample_lung': 800, 'biosample_ovarian': 794,
                               'geo_lung': 800, 'geo_ovarian': 800})
        self.assertEqual({k: c[k]['historically_motivated_candidate']['matches'] for k in got},
                         {k: 800 for k in got})
        self.assertEqual(c['geo_liver']['status'], 'expected label member missing')

    def test_w68_zero_support(self):
        z = self.zero
        self.assertEqual(z['released_blood_positive_labels'], 0)
        self.assertEqual(set(z['released_blood_exact_retrieval_counts'].values()), {0})
        self.assertEqual(z['workbook_recall_matrix'][1], [0, 0, 0])
        self.assertAlmostEqual(z['all_six']['F'], 2.740247265706394)
        self.assertAlmostEqual(z['all_six']['p'], .11248014006749694)
        self.assertAlmostEqual(z['omit_ovarian_blood']['F'], 2.9544773098774697)
        self.assertAlmostEqual(z['omit_ovarian_blood']['p'], .10944148751441368)
        self.assertAlmostEqual(z['all_six']['friedman'], 4.588235294117648)

    def test_w69_rival_metric_court(self):
        r = self.rival
        self.assertEqual(r['geo_blocks_matching_published_GEO'], [])
        ctl = r['biosample_positive_control']
        self.assertTrue(ctl['matches_published_BioSample'])
        self.assertAlmostEqual(ctl['F'], 27.682386100450653, places=6)
        self.assertAlmostEqual(ctl['p'], 8.380718243424183e-05, places=10)
        self.assertEqual(r['blocks']['geo-gpt4:recall']['status'], 'computed')
        self.assertAlmostEqual(r['blocks']['geo-gpt4:recall']['F'], 2.740247265706394)


if __name__ == '__main__':
    unittest.main()
