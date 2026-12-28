import copy
import itertools
import json
import unittest

from p77_w68_zero_support_statistics import calculate
from p77_w71_workbook_source_reconciliation import fingerprint, f_survival_general
from p77_w72_receipt_only_fingerprint_replication import (
    DF1_RANGE, DF2_RANGE, FP_FIELDS, PUBLISHED_GEO_F, PUBLISHED_GEO_P, TOL,
    W55_RECEIPT, W68_RECEIPT, W71_RECEIPT,
    audit, build_matrices, df_grid_scan, ordering_invariance, replicate_w71,
    subset_scan,
)


def _synthetic_w55():
    findings = []
    for repo in ('BioSample', 'GEO'):
        for metric in ('precision', 'recall', 'f1'):
            for method in (0, 1, 2):
                values = [round(0.1 * (method + 1) + 0.01 * (i + (repo == 'GEO')), 4)
                          for i in range(6)]
                findings.append({'repository': repo, 'metric': metric, 'method': method,
                                 'source_values': list(values), 'overview_values': list(values)})
    return {'findings': findings}


class BuildMatricesTests(unittest.TestCase):
    def test_shape_and_column_mapping(self):
        matrices = build_matrices(_synthetic_w55())
        self.assertEqual(len(matrices), 12)
        matrix = matrices[('source', 'BioSample', 'recall')]
        self.assertEqual(len(matrix), 6)
        self.assertTrue(all(len(row) == 3 for row in matrix))
        self.assertEqual(matrix[0][0], 0.1)
        self.assertEqual(matrix[0][2], 0.3)

    def test_rejects_missing_method_and_bad_values(self):
        broken = _synthetic_w55()
        broken['findings'] = broken['findings'][:-1]
        with self.assertRaises(ValueError):
            build_matrices(broken)
        short = _synthetic_w55()
        short['findings'][0]['source_values'] = [0.1, 0.2]
        with self.assertRaises(ValueError):
            build_matrices(short)
        alien = _synthetic_w55()
        alien['findings'][0]['repository'] = 'Other'
        with self.assertRaises(ValueError):
            build_matrices(alien)


class ReplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w55 = json.loads(W55_RECEIPT.read_text())
        cls.w71 = json.loads(W71_RECEIPT.read_text())
        cls.w68 = json.loads(W68_RECEIPT.read_text())

    def test_mutations_of_stored_w71_field_are_flagged(self):
        mutated = copy.deepcopy(self.w71)
        mutated['appendix_c_fingerprint']['geo-gpt4']['F'] += 1e-9
        result = replicate_w71(self.w55, mutated, self.w68)
        self.assertEqual(result['repositories']['GEO']['mismatches'], ['F'])
        self.assertIn('F', result['repositories']['GEO']['mismatches'])
        self.assertEqual(result['repositories']['BioSample']['mismatches'], [])

    def test_mutations_of_combined_percentage_are_flagged(self):
        mutated = copy.deepcopy(self.w71)
        mutated['macro_overall_checks']['combined_precision_percent'][1] += 1e-6
        result = replicate_w71(self.w55, mutated, self.w68)
        self.assertEqual(result['combined_macro']['mismatches'], ['combined_precision_percent[1]'])

    def test_w68_matrix_row_matches_w55_copy(self):
        result = replicate_w71(self.w55, self.w71, self.w68)
        self.assertEqual(result['w68_matrix_copy']['row_permutation_w55_index_for_each_w68_row'],
                         [0, 3, 1, 4, 2, 5])
        self.assertTrue(result['w68_matrix_copy']['distinct_rows'])


class InvarianceTests(unittest.TestCase):
    def _matrix(self):
        return [[0.0, 0.0, 0.435897435897435],
                [0.0, 0.0, 0.0],
                [0.0942760942760942, 0.0, 0.646319569120287],
                [0.8, 0.0, 0.0],
                [0.0, 0.122807017543859, 0.91578947368421],
                [0.0, 0.0, 0.642276422764227]]

    def test_row_permutation_leaves_fingerprint_equal(self):
        matrix = self._matrix()
        base = fingerprint(matrix)
        for perm in itertools.islice(itertools.permutations(range(6)), 120):
            fp = fingerprint([matrix[i] for i in perm])
            self.assertLessEqual(max(abs(fp[f] - base[f]) for f in FP_FIELDS), TOL)

    def test_cell_mutation_moves_fingerprint(self):
        matrix = self._matrix()
        base = fingerprint(matrix)
        matrix[0][2] = 0.9
        self.assertGreater(abs(fingerprint(matrix)['F'] - base['F']), 1e-3)

    def test_ordering_delta_detects_changed_value(self):
        w55 = _synthetic_w55()
        matrices = build_matrices(w55)
        result = ordering_invariance(matrices, w55)
        self.assertEqual(result['source_vs_overview_max_abs_delta'], 0.0)
        self.assertTrue(result['geo_recall_permutations']['invariant'])
        changed = build_matrices(w55)
        changed[('overview', 'GEO', 'recall')][0][0] += 0.05
        result = ordering_invariance(changed, w55)
        self.assertGreater(result['source_vs_overview_max_abs_delta'], 1e-6)


class SubsetScanTests(unittest.TestCase):
    def _matrix(self):
        return [[0.0, 0.0, 0.435897435897435],
                [0.0, 0.0, 0.0],
                [0.0942760942760942, 0.0, 0.646319569120287],
                [0.8, 0.0, 0.0],
                [0.0, 0.122807017543859, 0.91578947368421],
                [0.0, 0.0, 0.642276422764227]]

    def test_counts_all_57_subsets(self):
        result = subset_scan({('source', 'GEO', 'recall'): self._matrix()})
        self.assertEqual(result['blocks_total'], 57)
        self.assertEqual(result['non_estimable_blocks'], 0)
        self.assertEqual(result['f_band_hits'], 0)
        self.assertEqual(result['p_band_hits'], 0)

    def test_degenerate_matrix_is_counted_not_estimable(self):
        flat = [[0.25, 0.25, 0.25] for _ in range(6)]
        result = subset_scan({('source', 'GEO', 'recall'): flat})
        self.assertEqual(result['blocks_total'], 0)
        self.assertEqual(result['non_estimable_blocks'], 57)
        self.assertEqual(result['both_band_hits'], 0)

    def test_two_by_three_block_is_estimable(self):
        result = calculate(self._matrix()[:2])
        self.assertEqual(result['df'], [2, 2])
        self.assertTrue(result['F'] > 0)


class DfGridTests(unittest.TestCase):
    def test_printed_pair_and_inverse(self):
        result = df_grid_scan()
        self.assertEqual(result['pairs_checked'], len(DF1_RANGE) * len(DF2_RANGE))
        self.assertAlmostEqual(result['p_at_printed_df_2_10'], 0.3761249346716249, places=12)
        self.assertAlmostEqual(result['F_for_printed_p_at_df_2_10'], 0.8949089325396309, places=9)

    def test_grid_hits_recorded_with_band(self):
        result = df_grid_scan()
        for hit in result['p_band_hits']:
            self.assertLessEqual(abs(hit['p'] - PUBLISHED_GEO_P), 0.0005)
            self.assertIn(hit['df1'], DF1_RANGE)
            self.assertIn(hit['df2'], DF2_RANGE)
        self.assertEqual(len(result['p_band_hits']), 1)

    def test_invalid_df_rejected(self):
        with self.assertRaises(ValueError):
            f_survival_general(PUBLISHED_GEO_F, 0.0, 10.0)
        with self.assertRaises(ValueError):
            f_survival_general(-1.0, 2.0, 10.0)
        with self.assertRaises(ValueError):
            calculate([[0.1, 0.2]] * 1)


class CommittedReceiptContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = audit()

    def test_q1_replicates_w71_with_zero_delta(self):
        q1 = self.result['q1_receipt_only_replication']
        for repo in ('BioSample', 'GEO'):
            self.assertEqual(q1['repositories'][repo]['fields_compared'], 14)
            self.assertEqual(q1['repositories'][repo]['max_abs_delta'], 0.0)
            self.assertEqual(q1['repositories'][repo]['mismatches'], [])
        self.assertEqual(q1['combined_macro']['fields_compared'], 4)
        self.assertEqual(q1['combined_macro']['max_abs_delta'], 0.0)

    def test_q2_order_invariance_on_committed_matrices(self):
        q2 = self.result['q2_row_order_invariance']
        self.assertEqual(q2['w55_columns_with_different_row_order'], 12)
        self.assertEqual(q2['w55_columns_total'], 18)
        self.assertEqual(q2['source_vs_overview_max_abs_delta'], 0.0)
        self.assertEqual(q2['geo_recall_permutations']['permutations_checked'], 720)
        self.assertTrue(q2['geo_recall_permutations']['invariant'])

    def test_q3_no_subset_in_printed_band(self):
        q3 = self.result['q3_subset_scan']
        self.assertEqual(q3['matrices_scanned'], 12)
        self.assertEqual(q3['blocks_total'], 684)
        self.assertEqual(q3['non_estimable_blocks'], 0)
        self.assertEqual(q3['f_band_hits'], 0)
        self.assertEqual(q3['p_band_hits'], 0)
        self.assertEqual(q3['both_band_hits'], 0)
        self.assertGreater(q3['closest_to_f']['abs_F_delta'], 0.005)

    def test_q4_single_integer_df_hit(self):
        q4 = self.result['q4_df_grid_scan']
        self.assertEqual(q4['pairs_checked'], 600)
        self.assertEqual([(h['df1'], h['df2']) for h in q4['p_band_hits']], [(10, 13)])
        self.assertAlmostEqual(q4['p_at_printed_df_2_10'], 0.3761249346716249, places=12)

    def test_gap_register_and_inputs(self):
        self.assertEqual(self.result['gap_register'],
                         {'total': 16, 'F': 7, 'A': 6, 'B': 3, 'changed': False})
        for key in ('w55_receipt', 'w71_receipt', 'w68_receipt'):
            self.assertEqual(len(self.result['inputs'][key]['sha256']), 64)


if __name__ == '__main__':
    unittest.main()
