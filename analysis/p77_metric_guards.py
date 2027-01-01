"""P77 deterministic metric guards (W67/W68 audit lessons + Q64 variance notes).

Stdlib only. Guards three silent metric-reporting failures:
  - undefined 0/0 metrics such as the W68 GEO ovarian blood recall (zero positives)
    stay null with an explicit flag instead of being zero-filled into an aggregate;
  - exact duplicate JSON records are counted (W67 BioSample: 2,400 positions,
    2,309 distinct canonical JSON, 91 repeats);
  - printed F-tail p values are recomputed from (F, df1, df2) and checked against
    both display-rounding intervals (W67 Appendix C: F(2,10)=1.08 gives p=.3761249,
    not .439; BioSample F=27.68 gives 8.3838e-05, consistent with .0001).
Also provides Wilson 95% lower bounds (LAB-004), seed-variance and prompt-sensitivity
spread summaries (Bouthillier et al. 2021; Sclar et al. 2024), and the W68 four-stage
separation / eight-stage research loop schema hooks.
"""
from __future__ import annotations

import json
import math
from collections import Counter
from statistics import NormalDist

from p77_w67_anova_numeric_court import f_survival_numerator_df2
from p77_w71_workbook_source_reconciliation import f_survival_general

UNDEFINED_ZERO_DENOMINATOR = 'undefined_zero_denominator'


def _finite_nonnegative(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(label + ' must be a finite nonnegative number')
    if not math.isfinite(value) or value < 0:
        raise ValueError(label + ' must be a finite nonnegative number')
    return value


def ratio_metric(name, numerator, denominator):
    """Return a guarded ratio metric; a zero denominator is undefined, never 0.0.

    Preconditions: numerator and denominator are finite nonnegative numbers.
    Postcondition: defined=False with value None and an explicit flag when the
    denominator is zero; otherwise defined=True with value = numerator/denominator.
    """
    num = _finite_nonnegative(numerator, 'numerator')
    den = _finite_nonnegative(denominator, 'denominator')
    if den == 0:
        return {'name': name, 'numerator': num, 'denominator': den, 'value': None,
                'defined': False, 'flag': UNDEFINED_ZERO_DENOMINATOR}
    return {'name': name, 'numerator': num, 'denominator': den,
            'value': num / den, 'defined': True, 'flag': None}


def _finite_score(value, label):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(label + ' must be a finite number')
    if not math.isfinite(value):
        raise ValueError(label + ' must be a finite number')
    return float(value)


def recall_metric(hits, positives, name='recall'):
    """Return the guarded recall hits/positives (0/0 is undefined, not 0.0)."""
    hits = _finite_nonnegative(hits, 'hits')
    positives = _finite_nonnegative(positives, 'positives')
    if hits > positives:
        raise ValueError('hits cannot exceed positives')
    return ratio_metric(name, hits, positives)


def classification_metrics(tp, fp, fn):
    """Return precision, recall and F1 as guarded metrics from integer counts.

    F1 is 2*tp / (2*tp + fp + fn), so the same zero-denominator rule applies.
    """
    for label, value in (('tp', tp), ('fp', fp), ('fn', fn)):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(label + ' must be a nonnegative integer')
    return {
        'tp': tp, 'fp': fp, 'fn': fn,
        'precision': ratio_metric('precision', tp, tp + fp),
        'recall': ratio_metric('recall', tp, tp + fn),
        'f1': ratio_metric('f1', 2 * tp, 2 * tp + fp + fn),
    }


def aggregate_defined(metrics):
    """Mean over defined metrics only; undefined entries are counted, never zero-filled.

    Preconditions: non-empty list of ratio_metric dicts. Postcondition:
    mean_defined is None when every metric is undefined; undefined_indices lists
    the positions that were excluded from the mean.
    """
    if not isinstance(metrics, list) or not metrics:
        raise ValueError('metrics must be a non-empty list')
    values = []
    undefined = []
    for index, metric in enumerate(metrics):
        if not isinstance(metric, dict) or 'defined' not in metric or 'value' not in metric:
            raise ValueError('each metric must be a guarded metric dict')
        if not isinstance(metric['defined'], bool):
            raise ValueError('defined flag must be a bool')
        if metric['defined']:
            values.append(float(_finite_nonnegative(metric['value'], 'defined metric value')))
        else:
            if metric['value'] is not None:
                raise ValueError('undefined metric must carry value None')
            undefined.append(index)
    return {
        'n_total': len(metrics),
        'n_defined': len(values),
        'n_undefined': len(undefined),
        'undefined_indices': undefined,
        'has_undefined': bool(undefined),
        'mean_defined': (sum(values) / len(values)) if values else None,
    }


def canonical_record(record):
    """Return the canonical JSON text used for identical-record comparison.

    Preconditions: record is a dict or a JSON string. Postcondition: dict keys
    are sorted with no extra whitespace, so key order does not change identity;
    other input types raise TypeError.
    """
    if isinstance(record, str):
        try:
            record = json.loads(record)
        except json.JSONDecodeError as exc:
            raise ValueError('record string must be valid JSON') from exc
    if isinstance(record, dict):
        return json.dumps(record, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
    raise TypeError('record must be a dict or a canonical JSON string')


def duplicate_report(records):
    """Count exact duplicate records (W67 BioSample: 2,400 rows, 2,309 distinct, 91 repeats).

    Preconditions: iterable of dicts or canonical JSON strings. Postcondition:
    duplicates = total - distinct; duplicate_rate = duplicates / total (0.0 when empty).
    """
    keys = [canonical_record(record) for record in records]
    total = len(keys)
    if total == 0:
        return {'total': 0, 'distinct': 0, 'duplicates': 0, 'duplicate_rate': 0.0,
                'repeated_groups': 0, 'largest_repeat': 0}
    counts = Counter(keys)
    distinct = len(counts)
    duplicates = total - distinct
    repeated = [count for count in counts.values() if count > 1]
    return {'total': total, 'distinct': distinct, 'duplicates': duplicates,
            'duplicate_rate': duplicates / total,
            'repeated_groups': len(repeated),
            'largest_repeat': max(repeated) if repeated else 0}


def f_tail_crosscheck(f_value, df1, df2):
    """Compare the two repo F-tail implementations when numerator df is 2.

    W71 f_survival_general (regularized incomplete beta) is the general path;
    W67 f_survival_numerator_df2 (exact closed form for numerator df 2) is the
    independent reference. For other df1 values only the general p is returned.
    """
    general = f_survival_general(f_value, df1, df2)
    out = {'F': f_value, 'df1': df1, 'df2': df2, 'p_general': general}
    if df1 == 2:
        closed = f_survival_numerator_df2(f_value, df2)
        delta = abs(general - closed)
        out.update({'p_closed_form_df1_2': closed, 'abs_delta': delta,
                    'agree': delta <= 1e-12})
    return out


def f_p_discrepancy(f_value, df1, df2, reported_p, f_half_unit=0.005, p_half_unit=0.0005):
    """Check a printed F-tail p against the standard distribution and both rounding intervals.

    Precondition: reported_p in [0, 1]; half-units finite and nonnegative.
    Postcondition: consistent_after_both_roundings is True only when the recomputed
    p range for the displayed F rounding overlaps the printed p rounding interval.
    """
    if isinstance(reported_p, bool) or not isinstance(reported_p, (int, float)):
        raise ValueError('reported_p must be a number in [0, 1]')
    if not math.isfinite(reported_p) or not 0 <= reported_p <= 1:
        raise ValueError('reported_p must be a number in [0, 1]')
    for label, value in (('f_half_unit', f_half_unit), ('p_half_unit', p_half_unit)):
        if (isinstance(value, bool) or not isinstance(value, (int, float))
                or not math.isfinite(value) or value < 0):
            raise ValueError(label + ' must be a finite nonnegative number')
    p_computed = f_survival_general(f_value, df1, df2)
    p_low = f_survival_general(f_value + f_half_unit, df1, df2)
    p_high = f_survival_general(max(0.0, f_value - f_half_unit), df1, df2)
    reported_low = max(0.0, reported_p - p_half_unit)
    reported_high = min(1.0, reported_p + p_half_unit)
    consistent = p_low <= reported_high and p_high >= reported_low
    return {
        'F': f_value, 'df1': df1, 'df2': df2, 'reported_p': reported_p,
        'recomputed_p': p_computed,
        'p_range_allowing_F_rounding': [p_low, p_high],
        'p_range_allowing_reported_p_rounding': [reported_low, reported_high],
        'consistent_after_both_roundings': consistent,
        'discrepancy': not consistent,
    }


def wilson_interval(successes, n, confidence=0.95):
    """Wilson score interval for successes/n (LAB-004: 19/20 -> lower .76387).

    Preconditions: integer 0 <= successes <= n with n > 0; 0 < confidence < 1.
    Postcondition: lower <= point <= upper, with exact 0.0/1.0 at 0/n and n/n.
    """
    if isinstance(successes, bool) or isinstance(n, bool):
        raise ValueError('successes and n must be integers')
    if not isinstance(successes, int) or not isinstance(n, int) or n <= 0:
        raise ValueError('successes and n must be integers with n > 0')
    if not 0 <= successes <= n:
        raise ValueError('successes must lie in [0, n]')
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        raise ValueError('confidence must be a number in (0, 1)')
    if not math.isfinite(confidence) or not 0 < confidence < 1:
        raise ValueError('confidence must be a number in (0, 1)')
    z = NormalDist().inv_cdf(1.0 - (1.0 - confidence) / 2.0)
    point = successes / n
    denominator = 1.0 + z * z / n
    centre = (point + z * z / (2.0 * n)) / denominator
    half = z * math.sqrt((point * (1.0 - point) + z * z / (4.0 * n)) / n) / denominator
    lower = 0.0 if successes == 0 else max(0.0, centre - half)
    upper = 1.0 if successes == n else min(1.0, centre + half)
    return {'successes': successes, 'n': n, 'confidence': confidence, 'z': z,
            'point': point, 'lower': lower, 'upper': upper}


def seed_variance_summary(scores, claimed_delta=None):
    """Summarise per-seed scores (Bouthillier et al. 2021: report seed variance, not one point).

    Preconditions: at least two finite scores; claimed_delta optional finite number.
    Postcondition: n, mean, sample sd (ddof=1), min, max, spread = max - min,
    standard_error, and delta_exceeds_spread when claimed_delta is given.
    """
    values = [_finite_score(score, 'scores') for score in scores]
    if len(values) < 2:
        raise ValueError('at least two seed scores are required')
    n = len(values)
    mean = sum(values) / n
    variance = sum((value - mean) ** 2 for value in values) / (n - 1)
    sd = math.sqrt(variance)
    low, high = min(values), max(values)
    spread = high - low
    result = {'n': n, 'mean': mean, 'sd': sd, 'min': low, 'max': high,
              'spread': spread, 'standard_error': sd / math.sqrt(n)}
    if claimed_delta is not None:
        if (isinstance(claimed_delta, bool) or not isinstance(claimed_delta, (int, float))
                or not math.isfinite(claimed_delta)):
            raise ValueError('claimed_delta must be a finite number')
        result['claimed_delta'] = claimed_delta
        result['delta_exceeds_spread'] = abs(claimed_delta) > spread
    return result


def prompt_sensitivity_spread(rows, threshold=15.0):
    """Per-row spread across prompt formats (Sclar et al. 2024: max 76, median 7.5, 20% >= 15).

    Preconditions: non-empty rows, each with at least two finite scores; finite
    threshold. Postcondition: per-row max-min spreads, their max and median,
    and the count/fraction at or above the threshold (points).
    """
    if (isinstance(threshold, bool) or not isinstance(threshold, (int, float))
            or not math.isfinite(threshold) or threshold < 0):
        raise ValueError('threshold must be a finite nonnegative number')
    spreads = []
    for row in rows:
        values = [_finite_score(value, 'scores') for value in row]
        if len(values) < 2:
            raise ValueError('each row needs at least two prompt scores')
        spreads.append(max(values) - min(values))
    if not spreads:
        raise ValueError('at least one row is required')
    ordered = sorted(spreads)
    mid = len(ordered) // 2
    median = ordered[mid] if len(ordered) % 2 else 0.5 * (ordered[mid - 1] + ordered[mid])
    at_or_above = sum(1 for spread in spreads if spread >= threshold)
    return {'n_rows': len(spreads), 'spreads': spreads, 'max_spread': max(spreads),
            'median_spread': median, 'threshold': threshold,
            'n_at_or_above_threshold': at_or_above,
            'fraction_at_or_above_threshold': at_or_above / len(spreads)}


# W68 four-stage separation: representation fidelity -> retrievability ->
# standard adoption -> scientific testability. Improving one stage is not
# evidence for the next.
FOUR_STAGE_SEPARATION = {
    'representation_fidelity': '표현 충실도',
    'retrievability': '검색 가능성',
    'standard_adoption': '표준 채택',
    'scientific_testability': '과학적 검증 가능성',
}

# Eight-stage autonomous research loop harvested with Q64 (8—20261111.md).
EIGHT_STAGE_RESEARCH_LOOP = ('Discover', 'Plan', 'Acquire', 'Analyze', 'Verify',
                             'Adjudicate', 'Preserve', 'Iterate')


def selfcheck():
    """Return the deterministic reference checks for this guard module (no external bytes)."""
    return {
        'module': 'analysis/p77_metric_guards.py',
        'undefined_zero_recall': recall_metric(0, 0, 'GEO-ovarian-blood'),
        'classification_zero_support': classification_metrics(0, 0, 0),
        'w67_biosample_duplicate_fixture': duplicate_report(
            [{'position': index % 2309} for index in range(2400)]),
        'w67_f_tail_df1_2_crosscheck': f_tail_crosscheck(1.08, 2, 10),
        'w67_geo_printed_p': f_p_discrepancy(1.08, 2, 10, 0.439, 0.005, 0.0005),
        'w67_biosample_printed_p': f_p_discrepancy(27.68, 2, 10, 0.0001, 0.005, 0.00005),
        'wilson_lab004': {
            '19_of_20': wilson_interval(19, 20),
            '29_of_30': wilson_interval(29, 30),
            '57_of_60': wilson_interval(57, 60),
        },
        'seed_variance_fixture': seed_variance_summary(
            [10.0, 12.0, 11.0, 13.0, 14.0], claimed_delta=5.0),
        'prompt_sensitivity_fixture': prompt_sensitivity_spread(
            [[0.0, spread] for spread in (76, 15, 7.5, 7.5, 7.5, 7.5, 5, 5, 1, 1)],
            threshold=15.0),
        'four_stage_separation': FOUR_STAGE_SEPARATION,
        'eight_stage_research_loop': list(EIGHT_STAGE_RESEARCH_LOOP),
    }


if __name__ == '__main__':
    print(json.dumps(selfcheck(), indent=2, ensure_ascii=False))
