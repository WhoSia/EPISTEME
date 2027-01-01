"""Q455 edge-case regression tests for analysis/p77_metric_guards.py.

Each test pins one silent-poisoning hole found in the 2027-01-02 audit:
  - a `defined` flag that is not a bool (e.g. 'yes') and a NaN/negative/Inf
    "defined" value used to reach the mean;
  - recall_metric compared hits > positives before validating types, so a
    string hit raised TypeError instead of the documented ValueError;
  - a JSON-string record bypassed canonicalization, so '{"a": 1}' and
    {'a': 1} were counted as distinct while '{"a":1}' and {'a': 1} were not;
  - seed_variance_summary / prompt_sensitivity_spread coerced bools and
    numeric strings through float().
"""
import unittest

from p77_metric_guards import (
    aggregate_defined, canonical_record, duplicate_report, prompt_sensitivity_spread,
    recall_metric, seed_variance_summary,
)


class AggregateDefinedEdgeTests(unittest.TestCase):
    def test_non_bool_defined_flag_rejected(self):
        metric = recall_metric(1, 2)
        for flag in ('yes', 1, None):
            with self.assertRaises(ValueError):
                aggregate_defined([dict(metric, defined=flag)])

    def test_non_finite_or_negative_defined_value_rejected(self):
        metric = recall_metric(1, 2)
        for value in (float('nan'), float('inf'), -0.5, True, '0.5'):
            with self.assertRaises(ValueError):
                aggregate_defined([dict(metric, value=value)])

    def test_undefined_metric_with_numeric_value_still_rejected(self):
        metric = recall_metric(0, 0)
        with self.assertRaises(ValueError):
            aggregate_defined([dict(metric, value=0.0)])

    def test_valid_mix_still_aggregates(self):
        agg = aggregate_defined([recall_metric(0, 0), recall_metric(3, 4)])
        self.assertEqual((agg['n_defined'], agg['n_undefined']), (1, 1))
        self.assertAlmostEqual(agg['mean_defined'], 0.75)


class RecallMetricEdgeTests(unittest.TestCase):
    def test_non_numeric_counts_raise_value_error(self):
        for hits, positives in (('1', 2), (1, None), (float('nan'), 2), (True, 2)):
            with self.assertRaises(ValueError):
                recall_metric(hits, positives)

    def test_fractional_defined_recall_and_inversion_guard(self):
        self.assertAlmostEqual(recall_metric(1.5, 2.0)['value'], 0.75)
        with self.assertRaises(ValueError):
            recall_metric(3, 2)


class CanonicalStringEdgeTests(unittest.TestCase):
    def test_json_string_is_canonicalized_like_dict(self):
        self.assertEqual(canonical_record('{"b": 2, "a": 1}'), canonical_record({'a': 1, 'b': 2}))

    def test_mixed_dict_and_spaced_string_deduplicate(self):
        rep = duplicate_report([{'a': 1}, '{"a": 1}', '{"a":1}'])
        self.assertEqual((rep['total'], rep['distinct'], rep['duplicates']), (3, 1, 2))

    def test_reordered_key_string_deduplicates(self):
        rep = duplicate_report(['{"a":1,"b":2}', '{"b":2,"a":1}'])
        self.assertEqual((rep['distinct'], rep['duplicates']), (1, 1))

    def test_invalid_json_string_and_non_object_json_rejected(self):
        with self.assertRaises(ValueError):
            canonical_record('not json')
        with self.assertRaises(TypeError):
            canonical_record('[1, 2]')


class SpreadScoreTypeEdgeTests(unittest.TestCase):
    def test_bool_and_string_scores_rejected(self):
        with self.assertRaises(ValueError):
            seed_variance_summary([True, False])
        with self.assertRaises(ValueError):
            seed_variance_summary(['1', '2'])
        with self.assertRaises(ValueError):
            prompt_sensitivity_spread([[True, False], [0.0, 1.0]])
        with self.assertRaises(ValueError):
            prompt_sensitivity_spread([['0', '1']])

    def test_int_and_negative_float_scores_still_accepted(self):
        got = seed_variance_summary([-1, 1])
        self.assertEqual((got['spread'], got['mean']), (2.0, 0.0))
        spread = prompt_sensitivity_spread([[0, 3]])
        self.assertEqual(spread['max_spread'], 3.0)


if __name__ == '__main__':
    unittest.main()
