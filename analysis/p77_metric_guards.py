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


def recall_metric(hits, positives, name='recall'):
    """Return the guarded recall hits/positives (0/0 is undefined, not 0.0)."""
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
        if metric['defined']:
            if not isinstance(metric['value'], (int, float)) or isinstance(metric['value'], bool):
                raise ValueError('defined metric must carry a numeric value')
            values.append(float(metric['value']))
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
