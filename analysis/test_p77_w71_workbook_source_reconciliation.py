import math
import unittest

from p77_w67_anova_numeric_court import f_survival_numerator_df2
from p77_w71_workbook_source_reconciliation import (
    _workbook_cells, agreement, block_matrix, classify_triplet, f_survival_general,
    fingerprint, metric_triplet, regularized_incomplete_beta, _sample_variance,
)

W68_GEO_MATRIX = [
    [0.0, 0.0, 0.435897435897435],
    [0.0, 0.0, 0.0],
    [0.0942760942760942, 0.0, 0.646319569120287],
    [0.8, 0.0, 0.0],
    [0.0, 0.122807017543859, 0.91578947368421],
    [0.0, 0.0, 0.642276422764227],
]


class MetricTripletTests(unittest.TestCase):
    def test_tp_fp_fn_arithmetic(self):
        rows = [{'L': {'tissue': 'lung'}}, {'L': {'tissue': 'blood'}},
                {'L': {'tissue': 'lung'}}, {'L': {'tissue': 'other'}}]
        labels = ['lung', 'lung', 'unknown', 'blood']
        got = metric_triplet(rows, labels, 'L', 'lung')
        self.assertEqual((got['tp'], got['fp'], got['fn']), (1, 1, 1))
        self.assertAlmostEqual(got['precision'], 0.5)
        self.assertAlmostEqual(got['recall'], 0.5)
        self.assertAlmostEqual(got['f1'], 0.5)

    def test_zero_support_and_zero_hits_use_zero_convention(self):
        rows = [{'L': {'tissue': 'lung'}}]
        got = metric_triplet(rows, ['lung'], 'L', 'liver')
        self.assertEqual((got['tp'], got['fp'], got['fn']), (0, 0, 0))
        self.assertEqual((got['precision'], got['recall'], got['f1']), (0.0, 0.0, 0.0))

    def test_bad_inputs_raise(self):
        with self.assertRaises(ValueError):
            metric_triplet([], [], 'L', 'lung')
        with self.assertRaises(ValueError):
            metric_triplet([{'L': {'tissue': 'x'}}], ['x', 'y'], 'L', 'x')
        with self.assertRaises(ValueError):
            metric_triplet([{'L': 'string'}], ['x'], 'L', 'x')
        with self.assertRaises(ValueError):
            metric_triplet([{'L': {'tissue': 'x'}}], ['x'], 'L', '')


class CellClassificationTests(unittest.TestCase):
    def test_classify_and_mutation(self):
        book = {'precision': 0.0, 'recall': 0.0, 'f1': 0.0}
        trip = {'precision': 1.0, 'recall': 0.115789, 'f1': 0.207547}
        deltas = classify_triplet(book, trip)
        self.assertTrue(all(v > 1e-6 for v in deltas.values()))
        good = classify_triplet(trip, trip)
        self.assertTrue(all(v <= 1e-6 for v in good.values()))

    def test_non_numeric_cell_is_infinite_delta(self):
        deltas = classify_triplet({'precision': None, 'recall': 0.0, 'f1': 0.0},
                                  {'precision': 0.0, 'recall': 0.0, 'f1': 0.0})
        self.assertTrue(math.isinf(deltas['precision']))
        self.assertEqual(deltas['recall'], 0.0)

    def test_block_matrix_lung_organ_is_row_four(self):
        grid = [[0.0] * 8 for _ in range(28)]
        grid[25][2] = 0.5   # C26, lung-organ baseline recall cell
        grid[25][6] = 0.7   # G26, lung-blood baseline recall cell
        grid[4][2] = 0.25   # C5, ovarian-organ baseline recall cell
        matrix = block_matrix(grid, (2, 6))
        self.assertEqual(matrix[4][0], 0.5)
        self.assertEqual(matrix[5][0], 0.7)
        self.assertEqual(matrix[0][0], 0.25)
        book = _workbook_cells(grid, 'lung', 0, 'organ')
        self.assertEqual(book, {'precision': 0.0, 'recall': 0.5, 'f1': 0.0})


class DistributionTests(unittest.TestCase):
    def test_incomplete_beta_identities(self):
        self.assertEqual(regularized_incomplete_beta(1.0, 1.0, 0.5), 0.5)
        self.assertEqual(regularized_incomplete_beta(2.0, 3.0, 0.0), 0.0)
        self.assertEqual(regularized_incomplete_beta(2.0, 3.0, 1.0), 1.0)
        with self.assertRaises(ValueError):
            regularized_incomplete_beta(0.0, 1.0, 0.5)
        with self.assertRaises(ValueError):
            regularized_incomplete_beta(1.0, 1.0, 1.5)

    def test_f_survival_matches_w67_closed_form_for_df2(self):
        for f_value in (0.5, 1.08, 27.68):
            self.assertAlmostEqual(f_survival_general(f_value, 2.0, 10.0),
                                   f_survival_numerator_df2(f_value, 10.0), places=10)
        self.assertEqual(f_survival_general(0.0, 5.0, 5.0), 1.0)
        with self.assertRaises(ValueError):
            f_survival_general(-1.0, 5.0, 5.0)
        with self.assertRaises(ValueError):
            f_survival_general(1.0, 0.0, 5.0)

    def test_f_5_5_two_sided_tail(self):
        self.assertAlmostEqual(f_survival_general(3.325, 5.0, 5.0), 0.1066612, places=5)
        self.assertAlmostEqual(2.0 * f_survival_general(6.154, 5.0, 5.0), 0.067813, places=5)


class FingerprintTests(unittest.TestCase):
    def test_known_w68_geo_matrix(self):
        fp = fingerprint(W68_GEO_MATRIX)
        self.assertAlmostEqual(fp['F'], 2.740247265706394)
        self.assertAlmostEqual(fp['p'], 0.11248014006749694)
        self.assertAlmostEqual(fp['friedman'], 4.588235294117648)
        self.assertAlmostEqual(fp['var_d1'], 0.112955091, places=8)
        self.assertAlmostEqual(fp['var_d2'], 0.375571595, places=8)
        self.assertAlmostEqual(fp['variance_ratio'], 3.324963849, places=8)
        self.assertAlmostEqual(fp['variance_ratio_p_two_sided'], 0.2133263, places=5)

    def test_matrix_mutation_moves_fingerprint(self):
        mutated = [list(row) for row in W68_GEO_MATRIX]
        mutated[4][0] = 0.11578947368421053
        fp = fingerprint(mutated)
        self.assertAlmostEqual(fp['F'], 2.8555065242020063)
        self.assertNotAlmostEqual(fp['F'], fingerprint(W68_GEO_MATRIX)['F'])

    def test_sample_variance_rejects_short_input(self):
        self.assertAlmostEqual(_sample_variance([1.0, 2.0, 3.0, 4.0]), 5.0 / 3.0)
        with self.assertRaises(ValueError):
            _sample_variance([1.0])


class AgreementTests(unittest.TestCase):
    def test_printed_rounding_boundaries(self):
        self.assertTrue(agreement(0.112955, 0.113, 0.0005)['consistent'])
        self.assertTrue(agreement(27.682386, 27.68, 0.005)['consistent'])
        self.assertFalse(agreement(2.740247, 1.08, 0.005)['consistent'])
        self.assertFalse(agreement(0.11248, 0.439, 0.0005)['consistent'])
        self.assertTrue(agreement(1.085, 1.08, 0.005)['consistent'])
        self.assertFalse(agreement(1.0851, 1.08, 0.005)['consistent'])


if __name__ == '__main__':
    unittest.main()
