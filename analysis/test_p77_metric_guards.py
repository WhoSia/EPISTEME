import json
import math
import unittest
from pathlib import Path

from p77_metric_guards import (
    UNDEFINED_ZERO_DENOMINATOR, aggregate_defined, canonical_record,
    classification_metrics, duplicate_report, f_p_discrepancy, f_tail_crosscheck,
    ratio_metric, recall_metric,
)


class UndefinedMetricTests(unittest.TestCase):
    def test_zero_denominator_recall_is_undefined_not_zero(self):
        got = recall_metric(0, 0, 'GEO-ovarian-blood')
        self.assertIsNone(got['value'])
        self.assertFalse(got['defined'])
        self.assertEqual(got['flag'], UNDEFINED_ZERO_DENOMINATOR)

    def test_w68_zero_support_counts_keep_recall_undefined(self):
        got = classification_metrics(0, 0, 0)
        self.assertIsNone(got['recall']['value'])
        self.assertFalse(got['recall']['defined'])
        self.assertIsNone(got['precision']['value'])
        self.assertIsNone(got['f1']['value'])

    def test_defined_metrics_use_exact_ratios(self):
        got = classification_metrics(3, 0, 2)
        self.assertAlmostEqual(got['precision']['value'], 1.0)
        self.assertAlmostEqual(got['recall']['value'], 0.6)
        self.assertAlmostEqual(got['f1']['value'], 0.75)
        self.assertTrue(all(got[k]['defined'] for k in ('precision', 'recall', 'f1')))

    def test_aggregate_excludes_undefined_from_mean(self):
        metrics = [recall_metric(0, 0, 'blood'), recall_metric(4, 5, 'liver'),
                   recall_metric(1, 1, 'lung')]
        agg = aggregate_defined(metrics)
        self.assertEqual((agg['n_total'], agg['n_defined'], agg['n_undefined']), (3, 2, 1))
        self.assertEqual(agg['undefined_indices'], [0])
        self.assertTrue(agg['has_undefined'])
        self.assertAlmostEqual(agg['mean_defined'], 0.9)

    def test_all_undefined_mean_is_none(self):
        agg = aggregate_defined([recall_metric(0, 0, 'a'), recall_metric(0, 0, 'b')])
        self.assertIsNone(agg['mean_defined'])
        self.assertEqual(agg['n_undefined'], 2)

    def test_invalid_inputs_rejected(self):
        with self.assertRaises(ValueError):
            recall_metric(2, 1)
        with self.assertRaises(ValueError):
            ratio_metric('r', -1, 2)
        with self.assertRaises(ValueError):
            ratio_metric('r', 1, float('nan'))
        with self.assertRaises(ValueError):
            ratio_metric('r', True, 2)
        with self.assertRaises(ValueError):
            classification_metrics(1, -1, 0)
        with self.assertRaises(ValueError):
            aggregate_defined([])
        with self.assertRaises(ValueError):
            aggregate_defined([{'value': 1}])


class DuplicateRecordTests(unittest.TestCase):
    def test_w67_fixture_2400_rows_2309_distinct_91_repeats(self):
        records = [{'position': index % 2309} for index in range(2400)]
        rep = duplicate_report(records)
        self.assertEqual(rep['total'], 2400)
        self.assertEqual(rep['distinct'], 2309)
        self.assertEqual(rep['duplicates'], 91)
        self.assertAlmostEqual(rep['duplicate_rate'], 91 / 2400)
        self.assertEqual(rep['repeated_groups'], 91)

    def test_key_order_is_canonical(self):
        self.assertEqual(canonical_record({'b': 2, 'a': 1}), '{"a":1,"b":2}')
        rep = duplicate_report([{'a': 1, 'b': [2, 3]}, {'b': [2, 3], 'a': 1}])
        self.assertEqual((rep['distinct'], rep['duplicates']), (1, 1))

    def test_different_payload_is_not_a_duplicate(self):
        rep = duplicate_report([{'a': 1}, {'a': 2}])
        self.assertEqual(rep['duplicates'], 0)
        self.assertEqual(rep['duplicate_rate'], 0.0)

    def test_empty_and_invalid_inputs(self):
        empty = duplicate_report([])
        self.assertEqual((empty['total'], empty['duplicate_rate']), (0, 0.0))
        with self.assertRaises(TypeError):
            canonical_record([1, 2])
        with self.assertRaises(TypeError):
            duplicate_report([1, 2])


class FTailCrosscheckTests(unittest.TestCase):
    def test_closed_form_and_beta_agree_when_numerator_df_is_2(self):
        for f_value, df2 in ((0.0, 10), (1.08, 10), (27.68, 10), (5.0, 7)):
            got = f_tail_crosscheck(f_value, 2, df2)
            self.assertTrue(got['agree'])
            self.assertLessEqual(got['abs_delta'], 1e-12)

    def test_w67_geo_printed_p_is_outside_rounding(self):
        got = f_p_discrepancy(1.08, 2, 10, 0.439, 0.005, 0.0005)
        self.assertAlmostEqual(got['recomputed_p'], 0.376124934671626, places=12)
        self.assertFalse(got['consistent_after_both_roundings'])
        self.assertTrue(got['discrepancy'])

    def test_w67_biosample_negative_control_is_consistent(self):
        got = f_p_discrepancy(27.68, 2, 10, 0.0001, 0.005, 0.00005)
        self.assertTrue(got['consistent_after_both_roundings'])
        self.assertFalse(got['discrepancy'])

    def test_general_df_path_and_invalid_arguments(self):
        got = f_tail_crosscheck(2.0, 3, 12)
        self.assertNotIn('agree', got)
        self.assertAlmostEqual(got['p_general'],
                               f_p_discrepancy(2.0, 3, 12, 0.2)['recomputed_p'])
        with self.assertRaises(ValueError):
            f_p_discrepancy(1.08, 2, 10, 1.4)
        with self.assertRaises(ValueError):
            f_p_discrepancy(-1.0, 2, 10, 0.5)
        with self.assertRaises(ValueError):
            f_p_discrepancy(1.0, 2, 10, 0.5, -0.1, 0.0005)


if __name__ == '__main__':
    unittest.main()
