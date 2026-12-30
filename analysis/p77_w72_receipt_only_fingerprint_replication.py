"""W72: receipt-only replication and row-order invariance of the W71 Appendix C fingerprint.

Inputs are the committed W55, W71 and W68 receipts only; no external source
file is read. Recomputes the W71 fingerprint from the W55 6x3 matrices,
checks source-vs-overview ordering and all 720 row permutations, scans all
684 row-subset RM-ANOVA blocks for the printed GEO pair, and scans the
integer df grid.
"""
from __future__ import annotations

import hashlib
import itertools
import json
import math
import sys
from pathlib import Path
from typing import Any

from p77_w68_zero_support_statistics import calculate, calculate_many
from p77_w71_workbook_source_reconciliation import fingerprint, f_survival_general, f_survival_many

HERE = Path(__file__).resolve().parent
W55_RECEIPT = HERE / 'p77_w55_workbook_alignment_receipt.json'
W71_RECEIPT = HERE / 'p77_w71_workbook_source_reconciliation_receipt.json'
W68_RECEIPT = HERE / 'p77_w68_rule_and_zero_support_receipt.json'

REPOSITORIES = ('BioSample', 'GEO')
METRICS = ('precision', 'recall', 'f1')
ORDERINGS = ('source', 'overview')
W71_SHEET = {'BioSample': 'BioSample - GPT-4', 'GEO': 'geo-gpt4'}
FP_FIELDS = ('F', 'p', 'friedman', 'friedman_p', 'var_d1', 'var_d2',
             'variance_ratio', 'variance_ratio_p_two_sided')
PUBLISHED_GEO_F = 1.08
PUBLISHED_GEO_P = 0.439
F_HALF = 0.005
P_HALF = 0.0005
TOL = 1e-12
DF1_RANGE = range(1, 11)
DF2_RANGE = range(1, 61)


def _sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def build_matrices(w55: dict[str, Any]) -> dict[tuple[str, str, str], list[list[float]]]:
    """Return {(ordering, repository, metric): 6x3 matrix} from a W55 receipt.

    Precondition: the receipt holds one finding per repository x metric x
    method (0, 1, 2) with six finite source_values and overview_values.
    Postcondition: each matrix has six rows (query positions) and three
    columns (method 0, 1, 2).
    """
    findings = w55.get('findings')
    if not isinstance(findings, list) or not findings:
        raise ValueError('W55 receipt has no findings')
    cells: dict[tuple[str, str, str, int], list[float]] = {}
    for item in findings:
        if item['repository'] not in REPOSITORIES or item['metric'] not in METRICS:
            raise ValueError('Unexpected W55 repository or metric: %r'
                             % ((item['repository'], item['metric']),))
        method = item['method']
        if method not in (0, 1, 2):
            raise ValueError('Unexpected W55 method: %r' % (method,))
        for ordering in ORDERINGS:
            values = item[ordering + '_values']
            if len(values) != 6 or not all(isinstance(v, (int, float)) and math.isfinite(v)
                                           for v in values):
                raise ValueError('Expected six finite values per column')
            cells[(ordering, item['repository'], item['metric'], method)] = [float(v) for v in values]
    matrices: dict[tuple[str, str, str], list[list[float]]] = {}
    for ordering in ORDERINGS:
        for repository in REPOSITORIES:
            for metric in METRICS:
                cols = [cells.get((ordering, repository, metric, m)) for m in (0, 1, 2)]
                if any(col is None for col in cols):
                    raise ValueError('Missing W55 column for %s %s %s' % (ordering, repository, metric))
                matrices[(ordering, repository, metric)] = [
                    [cols[0][i], cols[1][i], cols[2][i]] for i in range(6)]
    return matrices


def _compare(value: float, stored: float) -> float:
    return abs(value - stored)


def replicate_w71(w55: dict[str, Any], w71: dict[str, Any], w68: dict[str, Any]) -> dict[str, Any]:
    """Q1: recompute the W71 receipt fields from the W55 matrices alone."""
    matrices = build_matrices(w55)
    stored_fp = w71['appendix_c_fingerprint']
    repositories: dict[str, Any] = {}
    for repository in REPOSITORIES:
        fp = fingerprint(matrices[('source', repository, 'recall')])
        target = stored_fp[W71_SHEET[repository]]
        deltas: dict[str, float] = {}
        for field in FP_FIELDS:
            deltas[field] = _compare(fp[field], target[field])
        for i, (mine, theirs) in enumerate(zip(fp['means'], target['means'])):
            deltas['means[%d]' % i] = _compare(mine, theirs)
            deltas['macro_recall_percent[%d]' % i] = _compare(
                100.0 * mine, target['macro_recall_percent'][i])
        mismatches = sorted(k for k, v in deltas.items() if v > TOL)
        repositories[repository] = {
            'fields_compared': len(deltas),
            'max_abs_delta': max(deltas.values()),
            'mismatches': mismatches,
        }
    recall_means = {r: fingerprint(matrices[('source', r, 'recall')])['means'] for r in REPOSITORIES}
    precision_means = {r: fingerprint(matrices[('source', r, 'precision')])['means'] for r in REPOSITORIES}
    combined_recall = [100.0 * 0.5 * (recall_means['BioSample'][i] + recall_means['GEO'][i])
                       for i in (0, 2)]
    combined_precision = [100.0 * 0.5 * (precision_means['BioSample'][i] + precision_means['GEO'][i])
                          for i in (0, 2)]
    overall = w71['macro_overall_checks']
    combined_deltas = {
        'combined_recall_percent[0]': _compare(combined_recall[0], overall['combined_recall_percent'][0]),
        'combined_recall_percent[1]': _compare(combined_recall[1], overall['combined_recall_percent'][1]),
        'combined_precision_percent[0]': _compare(combined_precision[0], overall['combined_precision_percent'][0]),
        'combined_precision_percent[1]': _compare(combined_precision[1], overall['combined_precision_percent'][1]),
    }
    w68_matrix = w68['zero_support']['matrix']
    w55_geo_recall = matrices[('source', 'GEO', 'recall')]
    permutation: list[int] = []
    for row in w68_matrix:
        match = next((i for i, candidate in enumerate(w55_geo_recall)
                      if all(math.isclose(a, b, rel_tol=0.0, abs_tol=1e-15)
                             for a, b in zip(candidate, row))), None)
        if match is None:
            raise ValueError('A W68 committed GEO recall row has no W55 copy')
        permutation.append(match)
    return {
        'repositories': repositories,
        'combined_macro': {
            'fields_compared': len(combined_deltas),
            'max_abs_delta': max(combined_deltas.values()),
            'mismatches': sorted(k for k, v in combined_deltas.items() if v > TOL),
        },
        'w68_matrix_copy': {
            'row_permutation_w55_index_for_each_w68_row': permutation,
            'rows_matched': len(permutation),
            'distinct_rows': len(set(permutation)) == 6,
        },
    }


def ordering_invariance(matrices: dict[tuple[str, str, str], list[list[float]]],
                        w55: dict[str, Any]) -> dict[str, Any]:
    """Q2: compare source- and overview-ordered fingerprints; permute the GEO recall rows."""
    rows = []
    max_delta = 0.0
    for repository in REPOSITORIES:
        for metric in METRICS:
            a = fingerprint(matrices[('source', repository, metric)])
            b = fingerprint(matrices[('overview', repository, metric)])
            delta = max(abs(a[f] - b[f]) for f in FP_FIELDS)
            max_delta = max(max_delta, delta)
            rows.append({'repository': repository, 'metric': metric, 'max_abs_delta': delta})
    differing = sum(1 for item in w55['findings']
                    if item['source_values'] != item['overview_values'])
    geo_recall = matrices[('source', 'GEO', 'recall')]
    base = fingerprint(geo_recall)
    permutations = 0
    perm_delta = 0.0
    for perm in itertools.permutations(range(len(geo_recall))):
        fp = fingerprint([geo_recall[i] for i in perm])
        perm_delta = max(perm_delta, max(abs(fp[f] - base[f]) for f in FP_FIELDS))
        permutations += 1
    return {
        'w55_columns_with_different_row_order': differing,
        'w55_columns_total': len(w55['findings']),
        'source_vs_overview': rows,
        'source_vs_overview_max_abs_delta': max_delta,
        'geo_recall_permutations': {
            'permutations_checked': permutations,
            'max_abs_delta': perm_delta,
            'invariant': perm_delta <= TOL,
        },
    }


def subset_scan(matrices: dict[tuple[str, str, str], list[list[float]]]) -> dict[str, Any]:
    """Q3: RM-ANOVA over every row subset of size 2-6 of the twelve committed matrices."""
    hits: list[dict[str, Any]] = []
    blocks = 0
    non_estimable = 0
    f_hits = 0
    p_hits = 0
    closest_f: dict[str, Any] | None = None
    specs = []
    for (ordering, repository, metric), matrix in sorted(matrices.items()):
        for size in range(2, 7):
            for rows in itertools.combinations(range(6), size):
                specs.append((ordering, repository, metric, rows, size,
                              [matrix[i] for i in rows]))
    results: list[dict[str, Any] | None] = [None] * len(specs)
    by_size: dict[int, list[int]] = {}
    for index, spec in enumerate(specs):
        by_size.setdefault(spec[4], []).append(index)
    for indices in by_size.values():
        computed = calculate_many([specs[index][5] for index in indices])
        for index, result in zip(indices, computed):
            results[index] = result
    for (ordering, repository, metric, rows, size, _matrix), result in zip(specs, results):
        if result is None:
            non_estimable += 1
            continue
        blocks += 1
        f_value, p_value = result['F'], result['p']
        in_f = abs(f_value - PUBLISHED_GEO_F) <= F_HALF
        in_p = abs(p_value - PUBLISHED_GEO_P) <= P_HALF
        f_hits += in_f
        p_hits += in_p
        record = {'ordering': ordering, 'repository': repository, 'metric': metric,
                  'rows': list(rows), 'n': size, 'F': f_value, 'p': p_value,
                  'abs_F_delta': abs(f_value - PUBLISHED_GEO_F)}
        if in_f and in_p:
            hits.append(record)
        if closest_f is None or record['abs_F_delta'] < closest_f['abs_F_delta']:
            closest_f = record
    return {
        'matrices_scanned': len(matrices),
        'blocks_total': blocks,
        'non_estimable_blocks': non_estimable,
        'f_band_hits': f_hits,
        'p_band_hits': p_hits,
        'both_band_hits': len(hits),
        'hits': hits,
        'closest_to_f': closest_f,
    }


def df_grid_scan(stat: float = PUBLISHED_GEO_F) -> dict[str, Any]:
    """Q4: integer F df1 in 1..10 x df2 in 1..60 evaluated at the printed statistic."""
    pairs = [(df1, df2) for df1 in DF1_RANGE for df2 in DF2_RANGE]
    p_values = f_survival_many([stat] * len(pairs),
                               [float(df1) for df1, _ in pairs],
                               [float(df2) for _, df2 in pairs])
    hits = []
    for (df1, df2), p_value in zip(pairs, p_values):
        if abs(p_value - PUBLISHED_GEO_P) <= P_HALF:
            hits.append({'df1': df1, 'df2': df2, 'p': p_value})
    lo, hi = 0.0, 10.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if f_survival_general(mid, 2.0, 10.0) > PUBLISHED_GEO_P:
            lo = mid
        else:
            hi = mid
    return {
        'statistic': stat,
        'df1_range': [DF1_RANGE.start, DF1_RANGE.stop - 1],
        'df2_range': [DF2_RANGE.start, DF2_RANGE.stop - 1],
        'pairs_checked': len(DF1_RANGE) * len(DF2_RANGE),
        'p_band_hits': hits,
        'p_at_printed_df_2_10': f_survival_general(stat, 2.0, 10.0),
        'F_for_printed_p_at_df_2_10': 0.5 * (lo + hi),
    }


def audit() -> dict[str, Any]:
    """Run Q1-Q4 on the committed receipts and return the W72 receipt body."""
    w55 = json.loads(W55_RECEIPT.read_text())
    w71 = json.loads(W71_RECEIPT.read_text())
    w68 = json.loads(W68_RECEIPT.read_text())
    matrices = build_matrices(w55)
    q1 = replicate_w71(w55, w71, w68)
    q2 = ordering_invariance(matrices, w55)
    q3 = subset_scan(matrices)
    q4 = df_grid_scan()
    return {
        'court': 'EPISTEME-P77-W72',
        'date': '2026-12-29',
        'role': 'Verifier',
        'base_head': 'e1174058b030468d93746dc1514f74daeb794909',
        'scope': ('Receipt-only replication of the W71 Appendix C fingerprint from the committed '
                  'W55 6x3 matrices, source-vs-overview row-order and 720-permutation invariance, '
                  'an exhaustive 684-block row-subset RM-ANOVA scan and an integer-df F-tail grid '
                  'scan. No external source file is read.'),
        'inputs': {
            'w55_receipt': {'path': 'analysis/' + W55_RECEIPT.name,
                            'bytes': W55_RECEIPT.stat().st_size, 'sha256': _sha256(W55_RECEIPT)},
            'w71_receipt': {'path': 'analysis/' + W71_RECEIPT.name,
                            'bytes': W71_RECEIPT.stat().st_size, 'sha256': _sha256(W71_RECEIPT)},
            'w68_receipt': {'path': 'analysis/' + W68_RECEIPT.name,
                            'bytes': W68_RECEIPT.stat().st_size, 'sha256': _sha256(W68_RECEIPT)},
        },
        'q1_receipt_only_replication': q1,
        'q2_row_order_invariance': q2,
        'q3_subset_scan': q3,
        'q4_df_grid_scan': q4,
        'gap_register': {'total': 16, 'F': 7, 'A': 6, 'B': 3, 'changed': False},
        'warning': ('Committed-receipt replay only: the W55 receipt is the committed copy of the '
                    'author workbook matrices; no raw workbook byte is re-read and no author 6x3 '
                    'statistical table or procedure is identified. The subset and df scans are '
                    'bounded grids, not proofs over all subsets or all real degrees of freedom.'),
    }


if __name__ == '__main__':
    print(json.dumps(audit(), indent=2))
