"""Benchmark the optional Rust kernels against the pure-Python baseline.

Two modes, both seeded and synthetic (no private bytes; the W72 cases read only
the committed receipts):

    python3 analysis/episteme_kernels_benchmark.py profile  [out.csv]
    python3 analysis/episteme_kernels_benchmark.py speedup  [out.csv]

`profile` writes the pure-Python baseline timings (EPISTEME_KERNELS=0) used to
choose the kernels. `speedup` measures both paths on identical inputs, asserts
exact parity on every case, and writes python_ms, kernel_ms and speedup. The
committed CSV receipts are
`analysis/episteme_kernels_profile_1c39a0e_20261231.csv` and
`analysis/episteme_kernels_speedup_20261231.csv`.
"""
from __future__ import annotations

import csv
import json
import os
import random
import statistics
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import episteme_kernels  # noqa: E402
import p77_metric_guards as guards  # noqa: E402
import p77_w66_parser_factorial_and_label_court as w66  # noqa: E402
import p77_w68_zero_support_statistics as w68  # noqa: E402
import p77_w71_workbook_source_reconciliation as w71  # noqa: E402
import p77_w72_receipt_only_fingerprint_replication as w72  # noqa: E402


class KernelSwitch:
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


def timed(fn, repeat):
    samples = []
    result = None
    for _ in range(repeat):
        start = time.perf_counter()
        result = fn()
        samples.append(time.perf_counter() - start)
    return statistics.median(samples), result


# ---------------------------------------------------------------- fixtures

def w66_fixture():
    rng = random.Random(42)
    cancers = ('liver', 'lung', 'ovarian')
    token_pool = ['blood', 'lung', 'liver', 'ovary', 'unknown', 'Blood', ' blood ', 'BLOOD']
    label_pool = ['blood', 'lung', 'liver', 'ovary', 'unknown']
    rows_by, labels_by = {}, {}
    for cancer in cancers:
        labels = [rng.choice(label_pool) for _ in range(800)]
        labels_by[cancer] = labels
        rows_by[cancer] = [{'BioSample': {'tissue': rng.choice(token_pool)},
                            'LLM': {'tissue': rng.choice(token_pool).strip().lower()},
                            'LLM+CEDAR': {'tissue': rng.choice(token_pool)}}
                           for _ in range(800)]
    return cancers, rows_by, labels_by


def w72_fixture():
    w55 = json.loads(w72.W55_RECEIPT.read_text())
    matrices = w72.build_matrices(w55)
    return w55, matrices


# ---------------------------------------------------------------- workloads

def make_cases():
    cancers, rows_by, labels_by = w66_fixture()
    w55, matrices = w72_fixture()
    ovarian_rows = rows_by['ovarian']
    ovarian_labels = labels_by['ovarian']
    six_by_three = matrices[('source', 'GEO', 'recall')]

    def w66_label_all():
        return [w66.label_consistency_scan(rows_by[c], labels_by[c]) for c in cancers]

    def w66_reversal():
        return w66.reversal_scan(ovarian_rows, ovarian_rows, ovarian_labels, 'blood')

    def w66_combined():
        return {'labels': w66_label_all(), 'reversal': w66_reversal()}

    def w72_ordering():
        return w72.ordering_invariance(matrices, w55)

    def w72_subset():
        return w72.subset_scan(matrices)

    def w72_df_grid():
        return w72.df_grid_scan()

    def w72_audit():
        result = w72.audit()
        return {key: result[key] for key in ('q1_receipt_only_replication',
                                             'q2_row_order_invariance',
                                             'q3_subset_scan', 'q4_df_grid_scan')}

    def calculate_single():
        return w68.calculate(six_by_three)

    def f_survival_single():
        return w71.f_survival_general(1.08, 2.0, 10.0)

    def f_p_discrepancy():
        return guards.f_p_discrepancy(1.08, 2, 10, 0.439, 0.005, 0.0005)

    def f_tail_crosscheck():
        return guards.f_tail_crosscheck(1.08, 2, 10)

    return [
        # key, workload, case, calls, repeat, fn, parity required
        ('w66_label_scan', 'w66_shift_scan', 'label_consistency_scan 3 cancers x 800 rows x 800 offsets',
         2400, 3, w66_label_all, True),
        ('w66_reversal_scan', 'w66_shift_scan', 'reversal_scan 800 rows x 800 offsets x 3 metrics',
         800, 3, w66_reversal, True),
        ('w66_combined', 'w66_shift_scan', 'audit circular-shift scans combined',
         3200, 3, w66_combined, True),
        ('w72_ordering', 'w72_receipt_audit', 'ordering_invariance 720 permutations',
         720, 20, w72_ordering, True),
        ('w72_subset', 'w72_receipt_audit', 'subset_scan 684 RM-ANOVA blocks',
         684, 20, w72_subset, True),
        ('w72_df_grid', 'w72_receipt_audit', 'df_grid_scan 600 df pairs + 200 bisection steps',
         800, 20, w72_df_grid, True),
        ('w72_audit', 'w72_receipt_audit', 'full receipt-only audit (q1-q4)',
         1, 20, w72_audit, True),
        ('calculate_single', 'kernel_micro', 'W68 calculate 6x3 matrix',
         1, 2000, calculate_single, True),
        ('f_survival_single', 'kernel_micro', 'W71 f_survival_general(1.08, 2, 10)',
         1, 2000, f_survival_single, True),
        ('f_p_discrepancy', 'metric_guards', 'f_p_discrepancy(1.08, 2, 10, .439)',
         1, 2000, f_p_discrepancy, True),
        ('f_tail_crosscheck', 'metric_guards', 'f_tail_crosscheck(1.08, 2, 10)',
         1, 2000, f_tail_crosscheck, True),
    ]


def python_only_cases():
    """Cases with no Rust kernel: reported as baseline profile rows only."""
    rng = random.Random(7)
    records = [{'gse': 'GSE%05d' % rng.randint(0, 500),
                'gsm': ['GSM%d' % rng.randint(0, 100000) for _ in range(3)],
                'tissue': rng.choice(['blood', 'lung', 'liver', 'ovary']),
                'age': rng.randint(1, 90), 'title': 'Sample %d' % index,
                'platform': 'GPL570'} for index in range(2400)]
    many = (records * 21)[:50000]

    def duplicate_2400():
        return guards.duplicate_report(records)

    def duplicate_50000():
        return guards.duplicate_report(many)

    def wilson_10000():
        return guards.wilson_interval(19, 20)

    def prompt_spread():
        rows = [[rng.random() * 100 for _ in range(10)] for _ in range(1000)]
        return guards.prompt_sensitivity_spread(rows)

    return [
        ('duplicate_report_2400', 'metric_guards', 'duplicate_report 2,400 records (W67 fixture)', 2400, 5, duplicate_2400),
        ('duplicate_report_50000', 'metric_guards', 'duplicate_report 50,000 records', 1, 3, duplicate_50000),
        ('wilson_interval', 'metric_guards', 'wilson_interval(19, 20)', 1, 500, wilson_10000),
        ('prompt_sensitivity_spread', 'metric_guards', 'prompt_sensitivity_spread 1000x10', 1, 20, prompt_spread),
    ]


# ---------------------------------------------------------------- modes

def run_profile(out_path: Path) -> None:
    rows = []
    with KernelSwitch('0'):
        cases = make_cases()
        for key, workload, case, calls, repeat, fn, _parity in cases:
            ms, _ = timed(fn, repeat)
            rows.append({
                'key': key, 'workload': workload, 'case': case, 'calls': calls,
                'repeat': repeat, 'python_ms': round(ms * 1000.0, 6),
                'ms_per_call': round(ms * 1000.0 / calls, 6),
                'note': 'pure Python (EPISTEME_KERNELS=0); baseline HEAD 1c39a0e',
            })
        for key, workload, case, calls, repeat, fn in python_only_cases():
            ms, _ = timed(fn, repeat)
            note = 'pure Python; no Rust kernel (CPython json encoder / NormalDist dominate)'
            rows.append({
                'key': key, 'workload': workload, 'case': case, 'calls': calls,
                'repeat': repeat, 'python_ms': round(ms * 1000.0, 6),
                'ms_per_call': round(ms * 1000.0 / calls, 6), 'note': note,
            })
    with out_path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print('wrote', out_path)


def run_speedup(out_path: Path) -> None:
    if not episteme_kernels.available():
        raise SystemExit('native kernel library not built: cargo build --release --manifest-path crates/episteme-kernels/Cargo.toml')
    rows = []
    for key, workload, case, calls, repeat, fn, parity_required in make_cases():
        with KernelSwitch('0'):
            python_ms, python_result = timed(fn, repeat)
        with KernelSwitch(None):
            kernel_ms, kernel_result = timed(fn, repeat)
        parity = 'exact' if python_result == kernel_result else 'MISMATCH'
        if parity_required and parity != 'exact':
            raise SystemExit('parity mismatch for ' + key)
        rows.append({
            'key': key, 'workload': workload, 'case': case, 'calls': calls,
            'repeat': repeat,
            'python_ms': round(python_ms * 1000.0, 6),
            'kernel_ms': round(kernel_ms * 1000.0, 6),
            'speedup': round(python_ms / kernel_ms, 3) if kernel_ms > 0 else '',
            'parity': parity,
        })
    for key, workload, case, calls, repeat, fn in python_only_cases():
        with KernelSwitch('0'):
            python_ms, _ = timed(fn, repeat)
        rows.append({
            'key': key, 'workload': workload, 'case': case, 'calls': calls,
            'repeat': repeat, 'python_ms': round(python_ms * 1000.0, 6),
            'kernel_ms': '', 'speedup': '', 'parity': 'n/a (no kernel)',
        })
    with out_path.open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print('wrote', out_path)


def main(argv: list[str]) -> None:
    if len(argv) not in (2, 3) or argv[1] not in ('profile', 'speedup'):
        raise SystemExit('usage: episteme_kernels_benchmark.py profile|speedup [out.csv]')
    default = ('episteme_kernels_profile_1c39a0e_20261231.csv' if argv[1] == 'profile'
               else 'episteme_kernels_speedup_20261231.csv')
    out_path = Path(argv[2]) if len(argv) == 3 else HERE / default
    if argv[1] == 'profile':
        run_profile(out_path)
    else:
        run_speedup(out_path)


if __name__ == '__main__':
    main(sys.argv)
