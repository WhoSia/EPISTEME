"""W71: workbook-to-source reconciliation and the Appendix C numeric fingerprint.

Re-derives the detail-sheet cells from the held Zenodo v2/v3 archive and the
released heuristic labels, matches them to the author workbook, and fingerprints
the Appendix C summary statistics recomputable from the workbook's 6x3 recall
matrices. Conditional, positional-pairing replay only: no author run, model
call or raw 6x3 statistical table is identified.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import zipfile
from pathlib import Path
from typing import Any

from p77_w68_label_rule_replay import SHA as ZIP_SHA, records
from p77_w68_zero_support_statistics import ROW_GROUPS, XLSX_SHA, calculate, read_sheet_grid
from p77_w69_geo_metric_rival_court import within_display_rounding
import episteme_kernels

METRICS = ('precision', 'recall', 'f1')
LAYERS = ('BioSample', 'LLM', 'LLM+CEDAR')
QUERY_COLS = {'organ': (2, 3, 4), 'blood': (6, 7, 8)}  # 1-based Excel columns B-D, F-H
CANCER_ROWS = {'ovarian': 5, 'liver': 18, 'lung': 26}
CANCER_QUERY = {'ovarian': 'ovary', 'liver': 'liver', 'lung': 'lung'}
EXACT_TOL = 1e-6
PUBLISHED_GEO = (1.08, 0.439)

GEO_SHEETS = {
    'geo-gpt4': {
        'ovarian': 'ovarian_cancer_gpt4_geo_output.json',
        'lung': 'lung_cancer_gpt4_geo_output.json',
        'liver': 'liver_cancer_gpt4_geo_output.json',
    },
    'Geo-llama3': {
        'ovarian': 'ovarian_cancer_llama3_geo_output.json',
        'lung': 'lung_cancer_llama3_geo_output.json',
        'liver': 'liver_cancer_llama3_geo_output.json',
    },
    'Geo-medllama': {
        'ovarian': 'ovarian_cancer_medllama_geo_output.json',
        'lung': 'lung_cancer_medllama_geo_output.json',
        'liver': 'liver_cancer_medllama_geo_output.json',
    },
}
GEO_LABELS = {
    'ovarian': 'annotated_800_geo_simple_ovary.txt',
    'lung': 'annotated_800_geo_simple_lung.txt',
}

BIOSAMPLE_SHEET = 'BioSample - GPT-4'
BIOSAMPLE_FILES = {
    'ovarian': 'ovarian_cancer_800_gpt_output.json',
    'lung': 'lung_cancer_800_gpt_output.json',
    'liver': 'liver_cancer_800_gpt_output_updated.json',
}
BIOSAMPLE_LABELS = {
    'ovarian': 'annotated_800_simple_ovary.txt',
    'lung': 'annotated_800_simple_lung.txt',
    'liver': 'annotated_800_simple_liver.txt',
}

# 0-based grid column pairs for the six-row block: (organ, blood).
BLOCK_COLS = {'precision': (1, 5), 'recall': (2, 6), 'f1': (3, 7)}

# (printed value, rounding half-unit) transcribed from R2 manuscript pp. 11-12.
PRINTED_APPENDIX_C = {
    'BioSample - GPT-4': {
        'F': (27.68, 0.005), 'p': (0.0001, 0.00005),
        'friedman': (9.48, 0.005), 'friedman_p': (0.0087, 0.00005),
        'var_d1': (0.013, 0.0005), 'var_d2': (0.080, 0.0005),
        'variance_ratio': (6.15, 0.005), 'variance_ratio_p_two_sided': (0.07, 0.005),
    },
    'geo-gpt4': {
        'F': (1.08, 0.005), 'p': (0.439, 0.0005),
        'friedman': (4.59, 0.005), 'friedman_p': (0.10, 0.005),
        'var_d1': (0.113, 0.0005), 'var_d2': (0.376, 0.0005),
        'variance_ratio': (3.32, 0.005), 'variance_ratio_p_two_sided': (0.21, 0.005),
    },
}
PRINTED_MACRO_RECALL = {
    'BioSample - GPT-4': (20.0, 21.0, 82.0),
    'geo-gpt4': (15.0, 3.0, 44.0),
}


def _verify_sha(path: str | Path, expected: str, label: str) -> str:
    """Check the file SHA-256 against expected; return it, raise ValueError otherwise."""
    digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if digest != expected:
        raise ValueError(label + ' SHA-256 mismatch: ' + digest)
    return digest


def metric_triplet(rows: list[dict[str, Any]], labels: list[str], layer: str, query: str) -> dict[str, Any]:
    """Return TP/FP/FN and precision, recall, F1 for one released layer and query.

    Preconditions: rows and labels are non-empty and equal length; every row
    has a dict under `layer`; query is a non-empty string. Postcondition: a
    metric whose denominator is 0 is reported as 0. Complexity O(n).
    """
    if not rows or len(rows) != len(labels):
        raise ValueError('Rows and positional labels must be non-empty and equal length')
    if not isinstance(query, str) or not query:
        raise ValueError('Query must be a non-empty string')
    hits = []
    for row in rows:
        layer_value = row.get(layer)
        if not isinstance(layer_value, dict):
            raise ValueError('Missing layer: ' + layer)
        hits.append(layer_value.get('tissue') == query)
    relevant = [label == query for label in labels]
    tp = sum(hit and rel for hit, rel in zip(hits, relevant))
    fp = sum(hit and not rel for hit, rel in zip(hits, relevant))
    fn = sum(not hit and rel for hit, rel in zip(hits, relevant))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {'tp': tp, 'fp': fp, 'fn': fn, 'precision': precision, 'recall': recall, 'f1': f1}


def _arm_tasks(cancers: tuple[str, ...]) -> list[tuple[str, int, str, str, str]]:
    """Return (cancer, arm index, layer, query key, query) tasks for one sheet."""
    tasks: list[tuple[str, int, str, str, str]] = []
    for cancer in cancers:
        for arm in (0, 1, 2):
            tasks.append((cancer, arm, LAYERS[arm], 'organ', CANCER_QUERY[cancer]))
            tasks.append((cancer, arm, LAYERS[arm], 'blood', 'blood'))
    return tasks


def _computed_cells(zf: zipfile.ZipFile, labels_by_cancer: dict[str, str],
                    files_by_cancer: dict[str, str], cancers: tuple[str, ...]) -> dict[Any, dict[str, Any]]:
    """Recompute every arm-task triplet for one sheet from the released archive bytes.

    Preconditions: every label and output member exists in the archive.
    Complexity O(cancers * 6 * 800), linear in the released row count.
    """
    cache: dict[str, tuple[list[dict[str, Any]], list[str]]] = {}
    for cancer in cancers:
        labels = zf.read('Data/' + labels_by_cancer[cancer]).decode('utf-8-sig').splitlines()
        cache[cancer] = (records(zf.read('Data/' + files_by_cancer[cancer])), labels)
    out: dict[Any, dict[str, Any]] = {}
    for cancer, arm, layer, query_key, query in _arm_tasks(cancers):
        rows, labels = cache[cancer]
        out[(cancer, arm, layer, query_key)] = metric_triplet(rows, labels, layer, query)
    return out


def _workbook_cells(grid: list[list[Any]], cancer: str, arm: int, query_key: str) -> dict[str, Any]:
    """Return the workbook precision/recall/F1 cells for one arm-task triple."""
    row = CANCER_ROWS[cancer] + arm
    cols = QUERY_COLS[query_key]
    return {name: grid[row - 1][cols[i] - 1] for i, name in enumerate(METRICS)}


def _abs_delta(book_value: Any, computed_value: float) -> float:
    """Return |workbook - computed|, or infinity when the workbook cell is not numeric."""
    if isinstance(book_value, bool) or not isinstance(book_value, (int, float)):
        return float('inf')
    return abs(float(book_value) - computed_value)


def classify_triplet(book: dict[str, Any], triplet: dict[str, Any]) -> dict[str, float]:
    """Return metric -> |workbook - recomputed| for one arm-task triple (inf if non-numeric)."""
    return {name: _abs_delta(book[name], triplet[name]) for name in METRICS}


def block_matrix(grid: list[list[Any]], cols0: tuple[int, int]) -> list[list[float]]:
    """Return the six-row block (3 cancers x 2 queries) for 0-based grid columns."""
    return [[grid[r - 1][c] for r in group] for group in ROW_GROUPS for c in cols0]


def reconcile_sheet(zf: zipfile.ZipFile, xlsx_path: str | Path, sheet: str,
                    files_by_cancer: dict[str, str], labels_by_cancer: dict[str, str],
                    cancers: tuple[str, ...]) -> dict[str, Any]:
    """Reconcile one workbook detail sheet against the released-source recomputation.

    Preconditions: the sheet exists in the pinned workbook and every member
    named in files_by_cancer and labels_by_cancer exists in the archive.
    Postcondition: exact cells are counted and every cell with |delta| > EXACT_TOL
    is listed with its workbook value, recomputed value and TP/FP/FN counts.
    """
    grid = read_sheet_grid(xlsx_path, sheet, 28, 8)
    computed = _computed_cells(zf, labels_by_cancer, files_by_cancer, cancers)
    exact_cells = 0
    mismatches = []
    for key, triplet in computed.items():
        cancer, arm, _layer, query_key = key
        book = _workbook_cells(grid, cancer, arm, query_key)
        deltas = classify_triplet(book, triplet)
        cell_exact = sum(delta <= EXACT_TOL for delta in deltas.values())
        exact_cells += cell_exact
        if cell_exact == len(METRICS):
            continue
        mismatches.append({
            'cancer': cancer, 'arm': arm, 'query': query_key,
            'workbook': book,
            'recomputed': {name: triplet[name] for name in METRICS},
            'counts': {k: triplet[k] for k in ('tp', 'fp', 'fn')},
            'max_abs_delta': max(deltas.values()),
        })
    total = len(computed) * len(METRICS)
    return {'sheet': sheet, 'cells_compared': total, 'cells_exact': exact_cells,
            'cells_inexact': total - exact_cells,
            'arm_tasks_compared': len(computed),
            'arm_tasks_exact': len(computed) - len(mismatches),
            'mismatches': mismatches}


def _sample_variance(values: list[float]) -> float:
    """Return the unbiased sample variance of a list of at least two numbers."""
    if len(values) < 2:
        raise ValueError('At least two values are required for a sample variance')
    mean = sum(values) / len(values)
    return sum((value - mean) ** 2 for value in values) / (len(values) - 1)


def _beta_continued_fraction(a: float, b: float, x: float) -> float:
    """Evaluate the incomplete-beta continued fraction (Lentz) for 0 <= x < 1."""
    tiny = 1e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, 201):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = tiny if abs(d) < tiny else d
        c = 1.0 + aa / c
        c = tiny if abs(c) < tiny else c
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = tiny if abs(d) < tiny else d
        c = 1.0 + aa / c
        c = tiny if abs(c) < tiny else c
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < 3e-15:
            break
    return h


def regularized_incomplete_beta(a: float, b: float, x: float) -> float:
    """Return the regularized incomplete beta I_x(a, b) for a, b > 0 and x in [0, 1]."""
    if not (a > 0 and b > 0):
        raise ValueError('Beta parameters must be positive')
    if not (0.0 <= x <= 1.0):
        raise ValueError('x must lie in [0, 1]')
    if x == 0.0:
        return 0.0
    if x == 1.0:
        return 1.0
    front = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                     + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _beta_continued_fraction(a, b, x) / a
    return 1.0 - front * _beta_continued_fraction(b, a, 1.0 - x) / b


def f_survival_general_python(f_value: float, df1: float, df2: float) -> float:
    """Return the standard F(df1, df2) upper-tail probability; raise on bad inputs."""
    if not (math.isfinite(f_value) and f_value >= 0 and df1 > 0 and df2 > 0):
        raise ValueError('Finite nonnegative F and positive degrees of freedom required')
    if f_value == 0:
        return 1.0
    x = df2 / (df2 + df1 * f_value)
    return regularized_incomplete_beta(df2 / 2.0, df1 / 2.0, x)


def f_survival_general(f_value: float, df1: float, df2: float) -> float:
    """Return f_survival_general_python(...), using the Rust kernel when available."""
    native = episteme_kernels.f_survival(f_value, df1, df2)
    if native is not None:
        return native
    return f_survival_general_python(f_value, df1, df2)


def f_survival_many(f_values, df1_values, df2_values):
    """Return one F upper-tail probability per aligned (F, df1, df2) triple."""
    native = episteme_kernels.f_survival_many(f_values, df1_values, df2_values)
    if native is not None:
        return native
    return [f_survival_general_python(f_value, df1, df2)
            for f_value, df1, df2 in zip(f_values, df1_values, df2_values)]


def fingerprint(matrix: list[list[float]]) -> dict[str, Any]:
    """Summarise a 6x3 recall matrix: RM-ANOVA, Friedman, d1/d2 variances, equal-variance F test.

    Preconditions: calculate(matrix) accepts the matrix (six rows of three
    finite values in [0, 1]). Postcondition: returns the W68 fields plus
    var_d1, var_d2, variance_ratio and variance_ratio_p_two_sided (df 5, 5).
    """
    base = calculate(matrix)
    var_d1 = _sample_variance([row[1] - row[0] for row in matrix])
    var_d2 = _sample_variance([row[2] - row[0] for row in matrix])
    if var_d1 <= 0 and var_d2 <= 0:
        raise ValueError('Both paired-difference variances are zero')
    ratio = float('inf') if var_d1 == 0 else var_d2 / var_d1
    two_sided = 0.0 if var_d1 == 0 else min(1.0, 2.0 * f_survival_general(ratio, 5.0, 5.0))
    return {**base, 'var_d1': var_d1, 'var_d2': var_d2,
            'variance_ratio': ratio, 'variance_ratio_p_two_sided': two_sided}


def agreement(computed: float, printed: float, half_unit: float) -> dict[str, Any]:
    """Compare a computed value with a printed value under its rounding half-unit."""
    delta = abs(computed - printed)
    return {'printed': printed, 'half_unit': half_unit, 'abs_delta': delta,
            'consistent': delta <= half_unit}


def block_means(xlsx_path: str | Path, sheet: str, cols0: tuple[int, int]) -> list[float]:
    """Return the three arm means of the six-row block for 0-based grid columns."""
    grid = read_sheet_grid(xlsx_path, sheet, 28, 8)
    return calculate(block_matrix(grid, cols0))['means']


def appendix_fingerprint(xlsx_path: str | Path) -> dict[str, Any]:
    """Fingerprint the two GPT-4 recall matrices and compare with printed Appendix C numbers."""
    out: dict[str, Any] = {}
    for sheet, printed in PRINTED_APPENDIX_C.items():
        grid = read_sheet_grid(xlsx_path, sheet, 28, 8)
        fp = fingerprint(block_matrix(grid, BLOCK_COLS['recall']))
        checks = {name: agreement(fp[name], value, half) for name, (value, half) in printed.items()}
        macro = [100.0 * mean for mean in fp['means']]
        macro_checks = [agreement(value, target, 0.5)
                        for value, target in zip(macro, PRINTED_MACRO_RECALL[sheet])]
        out[sheet] = {**fp, 'printed_checks': checks, 'macro_recall_percent': macro,
                      'macro_recall_printed_checks': macro_checks}
    return out


def macro_overall_checks(xlsx_path: str | Path) -> dict[str, Any]:
    """Check the printed across-dataset recall and precision percentages (18->63, 58->66)."""
    recall_means = [block_means(xlsx_path, sheet, BLOCK_COLS['recall'])
                    for sheet in ('BioSample - GPT-4', 'geo-gpt4')]
    precision_means = [block_means(xlsx_path, sheet, BLOCK_COLS['precision'])
                       for sheet in ('BioSample - GPT-4', 'geo-gpt4')]
    combined_recall = [100.0 * 0.5 * (recall_means[0][i] + recall_means[1][i]) for i in (0, 2)]
    combined_precision = [100.0 * 0.5 * (precision_means[0][i] + precision_means[1][i]) for i in (0, 2)]
    return {'combined_recall_percent': combined_recall,
            'combined_recall_checks': [agreement(combined_recall[0], 18.0, 0.5),
                                        agreement(combined_recall[1], 63.0, 0.5)],
            'combined_precision_percent': combined_precision,
            'combined_precision_checks': [agreement(combined_precision[0], 58.0, 0.5),
                                          agreement(combined_precision[1], 66.0, 0.5)]}


def corrected_geo_blocks(xlsx_path: str | Path, replacement: dict[str, float]) -> dict[str, Any]:
    """Substitute recomputed values into geo-gpt4 B26:D26 and recompute all three blocks.

    replacement maps each metric name to the recomputed lung-organ baseline
    (row index 4, baseline column 0 of the six-row block). No author file is
    changed; this is a what-if substitution on the workbook's own numbers.
    """
    grid = read_sheet_grid(xlsx_path, 'geo-gpt4', 28, 8)
    out: dict[str, Any] = {}
    for metric in METRICS:
        matrix = block_matrix(grid, BLOCK_COLS[metric])
        before = calculate(matrix)
        corrected = [list(row) for row in matrix]
        corrected[4][0] = replacement[metric]
        after = calculate(corrected)
        out[metric] = {
            'before': {'F': before['F'], 'p': before['p'], 'friedman': before['friedman']},
            'after': {'F': after['F'], 'p': after['p'], 'friedman': after['friedman']},
            'matches_published_after': within_display_rounding(
                after['F'], after['p'], PUBLISHED_GEO[0], PUBLISHED_GEO[1]),
        }
    return out


def _geo_reconciliation(zf: zipfile.ZipFile, xlsx_path: str | Path) -> dict[str, Any]:
    """Reconcile all three GEO sheets on the two cohorts whose labels are released."""
    return {sheet: reconcile_sheet(zf, xlsx_path, sheet, files, GEO_LABELS, ('ovarian', 'lung'))
            for sheet, files in GEO_SHEETS.items()}


def audit(zip_path: str | Path, xlsx_path: str | Path) -> dict[str, Any]:
    """Run the W71 reconciliation, Appendix C fingerprint and correction sensitivity."""
    zip_sha = _verify_sha(zip_path, ZIP_SHA, 'Zenodo ZIP')
    xlsx_sha = _verify_sha(xlsx_path, XLSX_SHA, 'Author XLSX')
    zf = zipfile.ZipFile(zip_path)
    try:
        if zf.testzip() is not None:
            raise ValueError('ZIP CRC mismatch')
        geo = _geo_reconciliation(zf, xlsx_path)
        biosample = reconcile_sheet(zf, xlsx_path, BIOSAMPLE_SHEET, BIOSAMPLE_FILES,
                                    BIOSAMPLE_LABELS, ('ovarian', 'lung', 'liver'))
    finally:
        zf.close()
    gpt4_mismatches = geo['geo-gpt4']['mismatches']
    replacement = next((m['recomputed'] for m in gpt4_mismatches
                        if m['cancer'] == 'lung' and m['query'] == 'organ'), None)
    correction = corrected_geo_blocks(xlsx_path, replacement) if replacement else None
    return {
        'court': 'EPISTEME-P77-W71',
        'inputs': {'zip_sha256': zip_sha, 'xlsx_sha256': xlsx_sha},
        'geo_reconciliation': {
            'sheets': geo,
            'cells_compared': sum(s['cells_compared'] for s in geo.values()),
            'cells_exact': sum(s['cells_exact'] for s in geo.values()),
            'arm_tasks_compared': sum(s['arm_tasks_compared'] for s in geo.values()),
            'arm_tasks_exact': sum(s['arm_tasks_exact'] for s in geo.values()),
            'mismatches': [m for s in geo.values() for m in s['mismatches']],
        },
        'biosample_gpt4_reconciliation': biosample,
        'appendix_c_fingerprint': appendix_fingerprint(xlsx_path),
        'macro_overall_checks': macro_overall_checks(xlsx_path),
        'correction_sensitivity': {'replacement': replacement, 'blocks': correction},
        'gap_register': {'total': 16, 'F': 7, 'A': 6, 'B': 3, 'changed': False},
        'warning': ('Conditional workbook replay with positional pairing only; no author run, '
                    'model identity or raw 6x3 statistical table is identified. The substitution '
                    'is a what-if on the workbook numbers, not a correction of the authors\' file.'),
    }


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('usage: python p77_w71_workbook_source_reconciliation.py Data.zip workbook.xlsx')
    print(json.dumps(audit(sys.argv[1], sys.argv[2]), indent=2))
