import json
import math
import unittest
from pathlib import Path

from p77_metric_guards import (
    UNDEFINED_ZERO_DENOMINATOR, aggregate_defined, canonical_record,
    classification_metrics, duplicate_report, ratio_metric, recall_metric,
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


if __name__ == '__main__':
    unittest.main()
