"""P77: exact-parity and fallback tests for the optional Rust kernels.

Covers the three native kernels in `crates/episteme-kernels/` (W68 RM-ANOVA +
Friedman statistic, W71 F upper tail, W66 circular-shift scans): seeded random
and boundary parity against the pure-Python functions, degenerate-input
parity (same ValueError or None), the `EPISTEME_KERNELS=0` fallback switch,
and end-to-end equality of the committed W72 and metric-guard receipts.
Kernel-only checks are skipped when the shared library has not been built.
"""
import json
import os
import random
import unittest
from pathlib import Path

import episteme_kernels
import p77_metric_guards as guards
import p77_w66_parser_factorial_and_label_court as w66
import p77_w68_zero_support_statistics as w68
import p77_w71_workbook_source_reconciliation as w71
import p77_w72_receipt_only_fingerprint_replication as w72

HERE = Path(__file__).resolve().parent
KERNEL_AVAILABLE = episteme_kernels.available()


class KernelSwitch:
    """Temporarily set or clear EPISTEME_KERNELS for one block."""

    def __init__(self, value):
        self.value = value

    def __enter__(self):
        self.old = os.environ.get('EPISTEME_KERNELS')
        if self.value is None:
            os.environ.pop('EPISTEME_KERNELS', None)
        else:
            os.environ['EPISTEME_KERNELS'] = self.value

    def __exit__(self, *_exc):
        if self.old is None:
            os.environ.pop('EPISTEME_KERNELS', None)
        else:
            os.environ['EPISTEME_KERNELS'] = self.old


class CalculateParityTests(unittest.TestCase):
    def _compare(self, matrix):
        try:
            expected = w68.calculate_python(matrix)
        except ValueError as error:
            with self.assertRaises(ValueError) as caught:
                w68.calculate(matrix)
            self.assertEqual(str(caught.exception), str(error))
            return
        self.assertEqual(w68.calculate(matrix), expected)

    def test_committed_w68_geo_matrix(self):
        receipt = json.loads((HERE / 'p77_w68_rule_and_zero_support_receipt.json').read_text())
        matrix = receipt['zero_support']['matrix']
        result = w68.calculate(matrix)
        self.assertEqual(result, w68.calculate_python(matrix))
        self.assertEqual(result['F'], 2.740247265706394)
        self.assertEqual(result['p'], 0.11248014006749693)
        self.assertEqual(result['friedman'], 4.588235294117648)

    def test_seeded_quantised_matrices(self):
        rng = random.Random(20261231)
        for _ in range(120):
            n = rng.randint(2, 8)
            digits = rng.choice([0, 1, 2, 3, 6, 17])
            matrix = [[round(rng.random(), digits) for _ in range(3)] for _ in range(n)]
            self._compare(matrix)

    def test_seeded_continuous_matrices(self):
        rng = random.Random(7)
        for _ in range(120):
            n = rng.randint(2, 8)
            matrix = [[rng.random() for _ in range(3)] for _ in range(n)]
            self._compare(matrix)

    def test_degenerate_and_invalid_inputs(self):
        self._compare([[0.2, 0.3, 0.4]] * 6)          # tie denominator non-positive
        self._compare([[0.2] * 3] * 4)                # tie denominator non-positive
        self._compare([[0.0, 0.5, 1.0]] * 5)          # ss_e == 0
        self._compare([[0.5, 0.5, 0.5]])              # n < 2
        self._compare([[0.5, 0.5, 0.5], [0.1, 0.2]])  # not three columns
        self._compare([[0.5, 1.5, 0.5], [0.1, 0.2, 0.3]])  # out of range
        self._compare([[float('nan'), 0.1, 0.2], [0.3, 0.4, 0.5]])
        self._compare([['x', 0.1, 0.2], [0.3, 0.4, 0.5]])

    def test_calculate_many_matches_single(self):
        rng = random.Random(11)
        for n in (2, 4, 6):
            matrices = []
            for _ in range(5):
                matrices.append([[round(rng.random(), 2) for _ in range(3)] for _ in range(n)])
            matrices.append([[0.2, 0.3, 0.4]] * n)    # degenerate, must map to None
            expected = []
            for matrix in matrices:
                try:
                    expected.append(w68.calculate_python(matrix))
                except ValueError:
                    expected.append(None)
            self.assertEqual(w68.calculate_many(matrices), expected)


class FSurvivalParityTests(unittest.TestCase):
    def test_seeded_grid_is_bit_exact(self):
        rng = random.Random(20261231)
        df1_values = [1, 2, 3, 4, 5, 6, 8, 10, 13, 20, 60]
        df2_values = [1, 2, 3, 5, 10, 13, 30, 60]
        for _ in range(800):
            f_value = rng.choice([0.0, 1e-9, rng.random() * 5, rng.random() * 200])
            if rng.random() < 0.7:
                df1 = float(rng.choice(df1_values))
                df2 = float(rng.choice(df2_values))
            else:
                df1 = rng.uniform(0.5, 80.0)
                df2 = rng.uniform(0.5, 120.0)
            self.assertEqual(w71.f_survival_general(f_value, df1, df2),
                             w71.f_survival_general_python(f_value, df1, df2))

    def test_w72_grid_points_exact(self):
        self.assertEqual(w71.f_survival_general(1.08, 2.0, 10.0), 0.3761249346716249)
        self.assertEqual(w71.f_survival_general(1.08, 10.0, 13.0), 0.43922272576819954)
        self.assertEqual(w71.f_survival_general(27.68, 2.0, 10.0), 8.383778242804631e-05)

    def test_boundary_and_invalid_inputs(self):
        self.assertEqual(w71.f_survival_general(0.0, 2.0, 10.0), 1.0)
        self.assertEqual(w71.f_survival_general(1.0, float('inf'), 10.0),
                         w71.f_survival_general_python(1.0, float('inf'), 10.0))
        for args in ((1.0, 0.0, 10.0), (1.0, 2.0, -1.0), (-1.0, 2.0, 10.0),
                     (float('nan'), 2.0, 10.0), (float('inf'), 2.0, 10.0)):
            with self.assertRaises(ValueError) as caught:
                w71.f_survival_general(*args)
            with self.assertRaises(ValueError) as expected:
                w71.f_survival_general_python(*args)
            self.assertEqual(str(caught.exception), str(expected.exception))

    def test_f_survival_many_matches_single(self):
        f_values = [1.08, 27.68, 0.5, 3.0]
        df1_values = [2.0, 2.0, 3.0, 10.0]
        df2_values = [10.0, 10.0, 7.0, 13.0]
        self.assertEqual(
            w71.f_survival_many(f_values, df1_values, df2_values),
            [w71.f_survival_general_python(f, d1, d2)
             for f, d1, d2 in zip(f_values, df1_values, df2_values)])


class CommittedReceiptParityTests(unittest.TestCase):
    def test_metric_guard_selfcheck_matches_receipt_both_modes(self):
        stored = json.loads((HERE / 'p77_metric_guard_receipt.json').read_text())
        for value in (None, '0'):
            with KernelSwitch(value):
                self.assertEqual(guards.selfcheck(), stored)

    def test_w72_audit_matches_receipt_both_modes(self):
        stored = json.loads((HERE / 'p77_w72_receipt_only_replication_receipt.json').read_text())
        keys = ('q1_receipt_only_replication', 'q2_row_order_invariance',
                'q3_subset_scan', 'q4_df_grid_scan')
        for value in (None, '0'):
            with KernelSwitch(value):
                result = w72.audit()
                for key in keys:
                    self.assertEqual(result[key], stored[key], key)


class LabelScanParityTests(unittest.TestCase):
    def test_small_edge_cases(self):
        rows = [
            {'BioSample': {'tissue': 'Blood'}},
            {'BioSample': {'tissue': ' blood '}},
            {'BioSample': {'tissue': 'BLOOD'}},
            {'BioSample': {'tissue': None}},
            {'BioSample': {}},
            {'BioSample': {'tissue': 'Straße'}},
            {'BioSample': {'tissue': 'STRASSE'}},
        ]
        labels = ['blood', 'lung', 'blood', 'blood', 'ovary', 'blood', 'lung']
        expected = [w66.label_consistency(rows, w66.rotate(labels, k)) for k in range(len(labels))]
        self.assertEqual(w66.label_consistency_scan(rows, labels), expected)
        single = [{'BioSample': {'tissue': 'lung'}}]
        self.assertEqual(w66.label_consistency_scan(single, ['lung']),
                         [w66.label_consistency(single, ['lung'])])

    def test_seeded_800_rows(self):
        rng = random.Random(42)
        tokens = ['blood', 'lung', 'liver', 'ovary', 'unknown', 'Blood', ' blood ', 'BLOOD']
        rows = [{'BioSample': {'tissue': rng.choice(tokens) if rng.random() > 0.02 else None}}
                for _ in range(800)]
        labels = [rng.choice(['blood', 'lung', 'liver', 'ovary', 'unknown']) for _ in range(800)]
        expected = [w66.label_consistency(rows, w66.rotate(labels, k)) for k in range(800)]
        self.assertEqual(w66.label_consistency_scan(rows, labels), expected)
        with KernelSwitch('0'):
            self.assertEqual(w66.label_consistency_scan(rows, labels), expected)

    def test_errors_match_python(self):
        for rows, labels in (([], []), ([{'BioSample': {}}], []),
                             ([{'BioSample': {}}, {'BioSample': {}}], ['a']),
                             ([{'BioSample': 'x'}], ['a'])):
            with self.assertRaises(ValueError) as caught:
                w66.label_consistency_scan(rows, labels)
            with self.assertRaises(ValueError) as expected:
                w66.label_consistency(rows, labels)
            self.assertEqual(str(caught.exception), str(expected.exception))


class ReversalScanParityTests(unittest.TestCase):
    def _rows(self, seed):
        rng = random.Random(seed)
        tokens = ['blood', 'lung', 'liver', 'ovary', 'unknown', 'Blood', ' blood ']
        return [{'BioSample': {'tissue': rng.choice(tokens)},
                 'LLM+CEDAR': {'tissue': rng.choice(tokens)}} for _ in range(800)]

    def test_seeded_800_rows_matches_python_loop(self):
        rows = self._rows(2026)
        rng = random.Random(99)
        labels = [rng.choice(['blood', 'lung', 'liver', 'ovary', 'unknown']) for _ in range(800)]
        expected = {metric: [w66.reversal(rows, rows, w66.rotate(labels, k), 'blood', metric)
                             for k in range(800)]
                    for metric in ('precision', 'recall', 'f1')}
        self.assertEqual(w66.reversal_scan(rows, rows, labels, 'blood'), expected)
        with KernelSwitch('0'):
            self.assertEqual(w66.reversal_scan(rows, rows, labels, 'blood'), expected)

    def test_validation_errors_match_python(self):
        rows = self._rows(1)
        labels = ['blood'] * 800
        with self.assertRaisesRegex(ValueError, '800'):
            w66.reversal_scan(rows[:799], rows[:799], labels, 'blood')
        with self.assertRaisesRegex(ValueError, '800'):
            w66.reversal_scan(rows, rows, labels[:799], 'blood')
        missing = [{'BioSample': {'tissue': 'blood'}} for _ in range(800)]
        with self.assertRaisesRegex(ValueError, 'Missing layer'):
            w66.reversal_scan(missing, rows, labels, 'blood')
        bad_layer = [{'BioSample': {'tissue': 'blood'}, 'LLM+CEDAR': 'x'} for _ in range(800)]
        with self.assertRaisesRegex(ValueError, 'dictionary'):
            w66.reversal_scan(bad_layer, rows, labels, 'blood')


class FallbackSwitchTests(unittest.TestCase):
    def test_env_switch_disables_kernel(self):
        with KernelSwitch('0'):
            self.assertFalse(episteme_kernels.available())
            self.assertIsNone(episteme_kernels.calculate([[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]))
        self.assertEqual(episteme_kernels.available(), KERNEL_AVAILABLE)

    @unittest.skipUnless(KERNEL_AVAILABLE, 'native library crates/episteme-kernels not built')
    def test_native_paths_are_exercised_when_built(self):
        with KernelSwitch(None):
            self.assertTrue(episteme_kernels.available())
            self.assertIsNotNone(
                episteme_kernels.calculate([[0.1, 0.2, 0.3], [0.4, 0.5, 0.6]]))
            self.assertIsNotNone(episteme_kernels.f_survival(1.08, 2.0, 10.0))


if __name__ == '__main__':
    unittest.main()
