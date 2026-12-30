"""W66: factorial parser and source-label circular-shift negative controls.

Requires the original held Sundaram v2/v3 Data.zip; conclusions concern
release artifacts with heuristic positionally joined labels, NOT the
published manuscript's run, accession gold truth, or AI causal effects.

python analysis/p77_w66_parser_factorial_and_label_court.py Data.zip
"""
import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
import sys
import zipfile

from p77_w65_query_parser_sensitivity import CONFIG, ZIP_SHA256, parse_stream
import episteme_kernels

MODES = {
    "exact": (False, False),
    "alias_only": (True, False),
    "normalize_only": (False, True),
    "alias_and_normalize": (True, True),
}


def contains(layer, query, alias=False, normalize=False):
    if not isinstance(layer, dict):
        raise ValueError('Expected dictionary-valued metadata layer')
    value = layer.get('tissue', layer.get('tissue_type')) if alias else layer.get('tissue')
    if normalize:
        return isinstance(value, str) and value.strip().casefold() == query.strip().casefold()
    return value == query.lower()


def metrics(rows, labels, layer, query, alias=False, normalize=False):
    if len(rows) != 800 or len(labels) != 800:
        raise ValueError('A verified 800-row positional pairing is required')
    if any(not isinstance(r, dict) or layer not in r for r in rows):
        raise ValueError('Missing layer or malformed record')
    hits = [contains(r[layer], query, alias, normalize) for r in rows]
    tp = sum(hit and truth == query for hit, truth in zip(hits, labels))
    fp = sum(hit and truth != query for hit, truth in zip(hits, labels))
    fn = sum(not hit and truth == query for hit, truth in zip(hits, labels))
    return {'tp': tp, 'fp': fp, 'fn': fn, 'hits': tp + fp,
            'precision': tp / (tp + fp) if tp + fp else 0.0,
            'recall': tp / (tp + fn) if tp + fn else 0.0,
            'f1': 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0}


def label_consistency(rows, labels):
    if len(rows) != len(labels) or not rows:
        raise ValueError('Source-label position mismatch')
    groups = defaultdict(Counter)
    for row, label in zip(rows, labels):
        if not isinstance(row, dict) or not isinstance(row.get('BioSample'), dict):
            raise ValueError('Missing original metadata')
        v = row['BioSample'].get('tissue')
        token = v.strip().casefold() if isinstance(v, str) else '<missing>'
        groups[token][label] += 1
    conflict_rows = sum(sum(c.values()) - max(c.values()) for c in groups.values())
    repeat_supported = sum(sum(c.values()) for c in groups.values() if sum(c.values()) >= 2)
    return {'distinct_normalized_tissue_values': len(groups),
            'tissue_values_with_multiple_labels': sum(len(c) > 1 for c in groups.values()),
            'minority_label_rows_within_same_tissue': conflict_rows,
            'rows_with_other_same_tissue_rows': repeat_supported}


def rotate(seq, shift):
    return seq[shift:] + seq[:shift]


def sign(value):
    return int(value > 1e-12) - int(value < -1e-12)


def reversal(model, source, labels, query, metric):
    def delta(norm):
        return (metrics(model, labels, 'LLM+CEDAR', query, False, norm)[metric] -
                metrics(source, labels, 'BioSample', query, False, norm)[metric])
    return sign(delta(False)) * sign(delta(True)) == -1


def label_consistency_scan(rows, labels):
    """Return [label_consistency(rows, rotate(labels, k)) for k in range(len(labels))].

    The tissue token of each row is normalised once (it does not change across
    rotations) and the O(n^2) token x label counting runs in the Rust kernel
    when available; otherwise the Python loop is used unchanged.
    """
    if len(rows) != len(labels) or not rows:
        raise ValueError('Source-label position mismatch')
    n = len(rows)
    token_index = {}
    tokens = []
    for row in rows:
        if not isinstance(row, dict) or not isinstance(row.get('BioSample'), dict):
            raise ValueError('Missing original metadata')
        v = row['BioSample'].get('tissue')
        token = v.strip().casefold() if isinstance(v, str) else '<missing>'
        if token not in token_index:
            token_index[token] = len(token_index)
        tokens.append(token_index[token])
    label_index = {}
    label_ids = []
    try:
        for label in labels:
            if label not in label_index:
                label_index[label] = len(label_index)
            label_ids.append(label_index[label])
    except TypeError:
        return [label_consistency(rows, rotate(labels, k)) for k in range(n)]
    native = episteme_kernels.label_shift_scan(tokens, label_ids, len(token_index), len(label_index))
    if native is None:
        return [label_consistency(rows, rotate(labels, k)) for k in range(n)]
    conflict, repeat, multi = native
    distinct = len(token_index)
    return [{'distinct_normalized_tissue_values': distinct,
             'tissue_values_with_multiple_labels': multi[k],
             'minority_label_rows_within_same_tissue': conflict[k],
             'rows_with_other_same_tissue_rows': repeat[k]} for k in range(n)]


def reversal_scan(model, source, labels, query):
    """Return {'precision': [...], 'recall': [...], 'f1': [...]} reversal flags per circular offset.

    Entry k equals reversal(model, source, rotate(labels, k), query, metric).
    Hit flags are computed once in Python with contains(); the O(n^2) shift
    comparison runs in the Rust kernel when available.
    """
    if len(model) != 800 or len(source) != 800 or len(labels) != 800:
        raise ValueError('A verified 800-row positional pairing is required')
    for rows in (model, source):
        if any(not isinstance(r, dict) or layer not in r
               for r in rows for layer in ('LLM+CEDAR', 'BioSample')):
            raise ValueError('Missing layer or malformed record')

    def flags(rows, layer, normalize):
        return [1 if contains(r[layer], query, False, normalize) else 0 for r in rows]

    model_exact = flags(model, 'LLM+CEDAR', False)
    model_norm = flags(model, 'LLM+CEDAR', True)
    source_exact = flags(source, 'BioSample', False)
    source_norm = flags(source, 'BioSample', True)
    truth = [1 if label == query else 0 for label in labels]
    native = episteme_kernels.reversal_scan(model_exact, model_norm, source_exact,
                                            source_norm, truth)
    if native is None:
        return {metric: [reversal(model, source, rotate(labels, k), query, metric)
                         for k in range(len(labels))]
                for metric in ('precision', 'recall', 'f1')}
    precision, recall_flags, f1_flags = native
    return {'precision': [bool(v) for v in precision],
            'recall': [bool(v) for v in recall_flags],
            'f1': [bool(v) for v in f1_flags]}


def audit(archive_path):
    raw = Path(archive_path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != ZIP_SHA256:
        raise ValueError('Original Zenodo source ZIP SHA-256 mismatch')
    rows_and_labels = {}
    cells = 0
    alias_changed = 0
    normalized_changed = 0
    rank_contrasts = 0
    rev_by_policy = Counter()
    ovarian = {}
    with zipfile.ZipFile(archive_path) as z:
        if z.testzip() is not None:
            raise ValueError('Invalid ZIP member CRC')
        for cancer, cfg in CONFIG.items():
            labels = z.read('Data/' + cfg['label']).decode('utf-8-sig').splitlines()
            if len(labels) != 800:
                raise ValueError('Expected 800 heuristic labels: ' + cancer)
            raw_gpt = parse_stream(z.read('Data/' + cfg['outputs']['gpt4'][0]))
            rows_and_labels[cancer] = (raw_gpt, labels)
            for model, (filename, layers) in cfg['outputs'].items():
                rows = parse_stream(z.read('Data/' + filename))
                for layer in layers:
                    for query in (cfg['query'], 'blood'):
                        score = {mode: metrics(rows, labels, layer, query, *opts)
                                 for mode, opts in MODES.items()}
                        cells += 1
                        alias_changed += score['exact'] != score['alias_only']
                        normalized_changed += score['exact'] != score['normalize_only']
                        if cancer == 'ovarian' and model == 'gpt4' and layer in ('BioSample', 'LLM+CEDAR'):
                            ovarian[f'{layer}_{query}'] = score
                if 'BioSample' not in layers:
                    raise ValueError('Output file lacks original source layer')
                for layer in ('LLM', 'LLM+CEDAR'):
                    if layer not in layers:
                        continue
                    for query in (cfg['query'], 'blood'):
                        src = {mode: metrics(rows, labels, 'BioSample', query, *opts)
                               for mode, opts in MODES.items()}
                        out = {mode: metrics(rows, labels, layer, query, *opts)
                               for mode, opts in MODES.items()}
                        for metric in ('precision', 'recall', 'f1'):
                            rank_contrasts += 1
                            base = sign(out['exact'][metric] - src['exact'][metric])
                            for mode in ('alias_only', 'normalize_only', 'alias_and_normalize'):
                                other = sign(out[mode][metric] - src[mode][metric])
                                rev_by_policy[mode] += base * other == -1
    # Shifting labels is a falsification diagnostic, not a randomization null or p-value.
    controls = {}
    for cancer, (rows, labels) in rows_and_labels.items():
        values = label_consistency_scan(rows, labels)
        controls[cancer] = {
            'original': values[0],
            'number_of_circular_offsets_with_zero_tissue_conflicts': sum(
                v['minority_label_rows_within_same_tissue'] == 0 for v in values),
            'min_conflict_rows_across_nonzero_offsets': min(
                v['minority_label_rows_within_same_tissue'] for v in values[1:]),
            'max_conflict_rows_across_nonzero_offsets': max(
                v['minority_label_rows_within_same_tissue'] for v in values[1:]),
        }
    ovarian_rows, ovarian_labels = rows_and_labels['ovarian']
    ovarian_scan = reversal_scan(ovarian_rows, ovarian_rows, ovarian_labels, 'blood')
    ovarian_rank_negative_control = {}
    for metric in ('recall', 'f1'):
        ovarian_rank_negative_control[metric] = {
            'rank_reversal_at_recorded_position': ovarian_scan[metric][0],
            'rank_reversals_under_all_800_circular_offsets': sum(ovarian_scan[metric]),
        }
    if cells != 56 or rank_contrasts != 108:
        raise ValueError('Unexpected data/model/query accounting')
    return {
        'original_zip_sha256': digest,
        'retrieval_cells': cells,
        'cells_changed_by_alias_only': alias_changed,
        'cells_changed_by_normalization_only': normalized_changed,
        'rank_metric_comparisons': rank_contrasts,
        'strict_rank_reversals_vs_original': dict(rev_by_policy),
        'ovarian_gpt4_factorial': ovarian,
        'source_label_circular_controls': controls,
        'ovarian_blood_reversal_shift_control': ovarian_rank_negative_control,
        'qualification': ('All results are conditional on positional pairing to a heuristic-label text file. '
                          'Circular offsets deliberately invalidate source-label linkage, '
                          'are NOT independent simulations or significance tests, and '
                          'cannot identify original author model/statistical execution.'),
    }


if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: p77_w66_parser_factorial_and_label_court.py original_Data.zip')
    print(json.dumps(audit(sys.argv[1]), ensure_ascii=False, indent=2))
