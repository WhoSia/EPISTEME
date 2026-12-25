import unittest
from p77_w69_geo_metric_rival_court import within_display_rounding


class RivalCourtTests(unittest.TestCase):
    def test_display_rounding_accepts_reported_pair_and_bounds(self):
        self.assertTrue(within_display_rounding(1.08, .439, 1.08, .439))
        self.assertTrue(within_display_rounding(1.084, .4394, 1.08, .439))
        self.assertTrue(within_display_rounding(1.076, .4386, 1.08, .439))

    def test_display_rounding_rejects_outside_pair(self):
        for F, p in ((1.0851, .439), (1.0749, .439), (1.08, .4396), (1.08, .4384), (2.740247, .112480)):
            self.assertFalse(within_display_rounding(F, p, 1.08, .439))

    def test_F_match_alone_is_not_enough(self):
        # F can match while the p that F implies (for df 2,10) does not: p must match too.
        self.assertFalse(within_display_rounding(1.08, .3761249, 1.08, .439))


if __name__ == '__main__':
    unittest.main()
