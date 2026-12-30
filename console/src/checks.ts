/**
 * Internal-consistency checks for the two committed P77 receipts.
 *
 * Each check is a pure function of the parsed receipt (plus, for the W72
 * input hashes, the repository bytes). Checks recompute what can be
 * recomputed in TypeScript without a statistics library: guarded-ratio
 * semantics, duplicate accounting, the exact F(2, df2) closed form, the
 * Wilson interval from its stored z, the Friedman/F tail of the recorded
 * closest subset, and the W55/W71/W68 receipt SHA-256 digests.
 */
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import type {
  FPrintedP,
  GuardedRatio,
  MetricGuardReceipt,
  W72Input,
  W72Receipt,
} from './schema.js';

export interface CheckResult {
  name: string;
  ok: boolean;
  detail: string;
}

const UNDEFINED_FLAG = 'undefined_zero_denominator';
const PUBLISHED_GEO_F = 1.08;
const PUBLISHED_GEO_P = 0.439;
const F_HALF = 0.005;
const P_HALF = 0.0005;

function close(actual: number, expected: number, tolerance = 1e-12): boolean {
  return Math.abs(actual - expected) <= tolerance;
}

function add(results: CheckResult[], name: string, ok: boolean, detail: string): void {
  results.push({ name, ok, detail });
}

/** Exact upper tail of F(2, df2): (df2 / (df2 + 2F))^(df2/2). */
export function closedFormF2(fValue: number, df2: number): number {
  return Math.pow(df2 / (df2 + 2 * fValue), df2 / 2);
}

/** Inverse of closedFormF2 at a tail probability p. */
export function inverseClosedFormF2(p: number, df2: number): number {
  return (df2 / 2) * (Math.pow(p, -2 / df2) - 1);
}

function checkGuardedRatio(name: string, ratio: GuardedRatio): CheckResult {
  const zeroDenominator = ratio.denominator === 0;
  const base = ratio.numerator >= 0 && ratio.denominator >= 0;
  if (zeroDenominator) {
    const ok = base
      && !ratio.defined
      && ratio.value === null
      && ratio.flag === UNDEFINED_FLAG;
    return {
      name,
      ok,
      detail: ok
        ? `0/${ratio.denominator} kept undefined (value null, flag ${UNDEFINED_FLAG})`
        : `zero denominator must stay undefined with flag ${UNDEFINED_FLAG}`,
    };
  }
  const ok = base
    && ratio.defined
    && ratio.value !== null
    && ratio.flag === null
    && close(ratio.value, ratio.numerator / ratio.denominator, 1e-15);
  return {
    name,
    ok,
    detail: ok
      ? `${ratio.numerator}/${ratio.denominator} defined = ${ratio.value}`
      : 'defined ratio must equal numerator/denominator with flag null',
  };
}

function checkPrintedP(name: string, value: FPrintedP, expectedDiscrepancy: boolean): CheckResult[] {
  const results: CheckResult[] = [];
  const recomputed = closedFormF2(value.F, value.df2);
  const [fLow, fHigh] = value.p_range_allowing_F_rounding;
  const [rLow, rHigh] = value.p_range_allowing_reported_p_rounding;
  add(
    results,
    `${name} recomputed p from F(2, df2) closed form`,
    value.df1 === 2 && close(value.recomputed_p, recomputed, 1e-15),
    `receipt ${value.recomputed_p} vs closed form ${recomputed}`,
  );
  add(
    results,
    `${name} recomputed p inside F-rounding range`,
    value.recomputed_p >= fLow && value.recomputed_p <= fHigh,
    `[${fLow}, ${fHigh}]`,
  );
  const overlap = fLow <= rHigh && fHigh >= rLow;
  add(
    results,
    `${name} rounding-interval overlap matches consistency flag`,
    overlap === value.consistent_after_both_roundings
      && value.discrepancy === !value.consistent_after_both_roundings,
    `overlap=${overlap} consistent=${value.consistent_after_both_roundings} discrepancy=${value.discrepancy}`,
  );
  add(
    results,
    `${name} discrepancy equals expected ${expectedDiscrepancy}`,
    value.discrepancy === expectedDiscrepancy,
    `discrepancy=${value.discrepancy}`,
  );
  return results;
}

export function checkMetricGuard(receipt: MetricGuardReceipt): CheckResult[] {
  const results: CheckResult[] = [];
  add(results, 'guard.module path', receipt.module === 'analysis/p77_metric_guards.py', receipt.module);

  const zeroRecall = receipt.undefined_zero_recall;
  add(
    results,
    'guard.undefined_zero_recall is 0/0',
    zeroRecall.numerator === 0 && zeroRecall.denominator === 0,
    `${zeroRecall.numerator}/${zeroRecall.denominator}`,
  );
  results.push(checkGuardedRatio('guard.undefined_zero_recall flag', zeroRecall));

  const classification = receipt.classification_zero_support;
  add(
    results,
    'guard.classification_zero_support counts are zero',
    classification.tp === 0 && classification.fp === 0 && classification.fn === 0,
    `tp=${classification.tp} fp=${classification.fp} fn=${classification.fn}`,
  );
  results.push(checkGuardedRatio('guard.classification precision', classification.precision));
  results.push(checkGuardedRatio('guard.classification recall', classification.recall));
  results.push(checkGuardedRatio('guard.classification f1', classification.f1));
  add(
    results,
    'guard.classification denominators match count formulas',
    classification.precision.denominator === classification.tp + classification.fp
      && classification.recall.denominator === classification.tp + classification.fn
      && classification.f1.denominator === 2 * classification.tp + classification.fp + classification.fn,
    'precision tp+fp, recall tp+fn, f1 2tp+fp+fn',
  );

  const duplicates = receipt.w67_biosample_duplicate_fixture;
  add(
    results,
    'guard.duplicate fixture W67 counts',
    duplicates.total === 2400 && duplicates.distinct === 2309 && duplicates.duplicates === 91
      && duplicates.duplicates === duplicates.total - duplicates.distinct
      && close(duplicates.duplicate_rate, duplicates.duplicates / duplicates.total, 1e-15)
      && duplicates.repeated_groups === 91 && duplicates.largest_repeat === 2,
    `${duplicates.total} rows, ${duplicates.distinct} distinct, ${duplicates.duplicates} repeats`,
  );

  const crosscheck = receipt.w67_f_tail_df1_2_crosscheck;
  add(
    results,
    'guard.F tail crosscheck agrees',
    crosscheck.agree
      && crosscheck.abs_delta <= 1e-12
      && close(crosscheck.abs_delta, Math.abs(crosscheck.p_general - crosscheck.p_closed_form_df1_2), 1e-20)
      && close(crosscheck.p_closed_form_df1_2, closedFormF2(crosscheck.F, crosscheck.df2), 1e-15),
    `abs_delta=${crosscheck.abs_delta}`,
  );

  results.push(...checkPrintedP('guard.GEO printed p', receipt.w67_geo_printed_p, true));
  results.push(...checkPrintedP('guard.BioSample printed p', receipt.w67_biosample_printed_p, false));

  const wilsonEntries = Object.entries(receipt.wilson_lab004);
  add(results, 'guard.wilson_lab004 has three LAB-004 intervals', wilsonEntries.length === 3,
    wilsonEntries.map(([key]) => key).join(', '));
  for (const [key, interval] of wilsonEntries) {
    const point = interval.successes / interval.n;
    const denominator = 1 + (interval.z * interval.z) / interval.n;
    const centre = (point + (interval.z * interval.z) / (2 * interval.n)) / denominator;
    const half = (interval.z
      * Math.sqrt((point * (1 - point) + (interval.z * interval.z) / (4 * interval.n)) / interval.n))
      / denominator;
    const lower = interval.successes === 0 ? 0 : Math.max(0, centre - half);
    const upper = interval.successes === interval.n ? 1 : Math.min(1, centre + half);
    const ok = interval.confidence === 0.95
      && close(interval.z, 1.9599639845400536, 1e-12)
      && close(interval.point, point, 1e-15)
      && interval.lower <= interval.point && interval.point <= interval.upper
      && interval.lower >= 0 && interval.upper <= 1
      && close(interval.lower, lower, 1e-12) && close(interval.upper, upper, 1e-12);
    add(results, `guard.wilson ${key}`, ok,
      `${interval.successes}/${interval.n} -> [${interval.lower}, ${interval.upper}]`);
  }
  const lab004 = receipt.wilson_lab004['19_of_20'];
  add(
    results,
    'guard.wilson LAB-004 19/20 lower .76387',
    lab004 !== undefined && close(lab004.lower, 0.763868806553258, 1e-12),
    lab004 === undefined ? 'missing 19_of_20' : String(lab004.lower),
  );

  const seed = receipt.seed_variance_fixture;
  add(
    results,
    'guard.seed variance summary internal consistency',
    seed.n === 5 && seed.spread === seed.max - seed.min
      && seed.mean >= seed.min && seed.mean <= seed.max
      && seed.sd > 0
      && close(seed.standard_error, seed.sd / Math.sqrt(seed.n), 1e-15)
      && seed.delta_exceeds_spread === Math.abs(seed.claimed_delta) > seed.spread
      && seed.mean === 12 && seed.spread === 4,
    `mean=${seed.mean} sd=${seed.sd} spread=${seed.spread}`,
  );

  const prompt = receipt.prompt_sensitivity_fixture;
  const sortedSpreads = [...prompt.spreads].sort((left, right) => left - right);
  const middle = Math.floor(sortedSpreads.length / 2);
  const median = sortedSpreads.length % 2 === 0
    ? 0.5 * ((sortedSpreads[middle - 1] ?? 0) + (sortedSpreads[middle] ?? 0))
    : (sortedSpreads[middle] ?? 0);
  const atOrAbove = prompt.spreads.filter((spread) => spread >= prompt.threshold).length;
  add(
    results,
    'guard.prompt sensitivity spread internal consistency',
    prompt.n_rows === prompt.spreads.length && prompt.n_rows === 10
      && prompt.max_spread === Math.max(...prompt.spreads)
      && close(prompt.median_spread, median, 1e-15)
      && prompt.threshold === 15
      && prompt.n_at_or_above_threshold === atOrAbove
      && close(prompt.fraction_at_or_above_threshold, atOrAbove / prompt.n_rows, 1e-15)
      && prompt.max_spread === 76 && prompt.median_spread === 7.5,
    `max=${prompt.max_spread} median=${prompt.median_spread} n>=15=${atOrAbove}`,
  );

  const stageKeys = Object.keys(receipt.four_stage_separation);
  add(
    results,
    'guard.four_stage_separation keys',
    stageKeys.length === 4
      && ['representation_fidelity', 'retrievability', 'standard_adoption', 'scientific_testability']
        .every((key) => stageKeys.includes(key)),
    stageKeys.join(', '),
  );
  const loop = receipt.eight_stage_research_loop;
  add(
    results,
    'guard.eight_stage_research_loop order',
    loop.length === 8 && new Set(loop).size === 8
      && loop.join('>') === 'Discover>Plan>Acquire>Analyze>Verify>Adjudicate>Preserve>Iterate',
    loop.join('>'),
  );
  return results;
}

export function checkW72(receipt: W72Receipt): CheckResult[] {
  const results: CheckResult[] = [];
  add(results, 'w72.court', receipt.court === 'EPISTEME-P77-W72', receipt.court);
  add(results, 'w72.role', receipt.role === 'Verifier', receipt.role);
  const gap = receipt.gap_register;
  add(
    results,
    'w72.gap register unchanged 16 = F7 + A6 + B3',
    gap.total === 16 && gap.F === 7 && gap.A === 6 && gap.B === 3
      && gap.F + gap.A + gap.B === gap.total && !gap.changed,
    `total=${gap.total} F=${gap.F} A=${gap.A} B=${gap.B} changed=${gap.changed}`,
  );

  const q1 = receipt.q1_receipt_only_replication;
  for (const repository of ['BioSample', 'GEO']) {
    const entry = q1.repositories[repository];
    add(
      results,
      `w72.q1 ${repository} receipt replication`,
      entry !== undefined && entry.fields_compared === 14 && entry.max_abs_delta === 0
        && entry.mismatches.length === 0,
      entry === undefined
        ? 'missing repository'
        : `${entry.fields_compared} fields, max delta ${entry.max_abs_delta}`,
    );
  }
  add(
    results,
    'w72.q1 combined macro replication',
    q1.combined_macro.fields_compared === 4 && q1.combined_macro.max_abs_delta === 0
      && q1.combined_macro.mismatches.length === 0,
    `fields=${q1.combined_macro.fields_compared} delta=${q1.combined_macro.max_abs_delta}`,
  );
  const copy = q1.w68_matrix_copy;
  const permutationSorted = [...copy.row_permutation_w55_index_for_each_w68_row]
    .sort((left, right) => left - right);
  add(
    results,
    'w72.q1 W68 matrix copy is a 6-row permutation',
    copy.rows_matched === 6 && copy.distinct_rows
      && copy.row_permutation_w55_index_for_each_w68_row.length === 6
      && permutationSorted.join(',') === '0,1,2,3,4,5',
    copy.row_permutation_w55_index_for_each_w68_row.join(','),
  );

  const q2 = receipt.q2_row_order_invariance;
  add(
    results,
    'w72.q2 720 row permutations invariant',
    q2.geo_recall_permutations.permutations_checked === 720
      && q2.geo_recall_permutations.invariant
      && q2.geo_recall_permutations.max_abs_delta === 0
      && q2.source_vs_overview_max_abs_delta === 0
      && q2.source_vs_overview.length === 6
      && q2.source_vs_overview.every((row) => row.max_abs_delta === 0),
    `permuations=${q2.geo_recall_permutations.permutations_checked}, source-vs-overview rows=${q2.source_vs_overview.length}`,
  );
  add(
    results,
    'w72.q2 differing W55 columns counted inside total',
    q2.w55_columns_with_different_row_order === 12
      && q2.w55_columns_with_different_row_order <= q2.w55_columns_total
      && q2.w55_columns_total === 18,
    `${q2.w55_columns_with_different_row_order}/${q2.w55_columns_total}`,
  );

  const q3 = receipt.q3_subset_scan;
  add(
    results,
    'w72.q3 684 subset blocks, no printed-band hits',
    q3.matrices_scanned === 12 && q3.blocks_total === 684 && q3.non_estimable_blocks === 0
      && q3.f_band_hits === 0 && q3.p_band_hits === 0 && q3.both_band_hits === 0
      && q3.hits.length === 0,
    `blocks=${q3.blocks_total} hits=${q3.both_band_hits}`,
  );
  const closest = q3.closest_to_f;
  if (closest === null) {
    add(results, 'w72.q3 closest subset recorded', false, 'closest_to_f is null');
  } else {
    const df2 = (closest.n - 1) * 2;
    add(
      results,
      'w72.q3 closest subset recomputed from its F',
      closest.rows.length === closest.n && closest.n >= 2 && closest.n <= 6
        && closest.abs_F_delta === Math.abs(closest.F - PUBLISHED_GEO_F)
        && closest.abs_F_delta > F_HALF
        && close(closest.p, closedFormF2(closest.F, df2), 1e-15),
      `n=${closest.n} F=${closest.F} p=${closest.p} abs_F_delta=${closest.abs_F_delta}`,
    );
  }

  const q4 = receipt.q4_df_grid_scan;
  const df1Span = q4.df1_range[1] - q4.df1_range[0] + 1;
  const df2Span = q4.df2_range[1] - q4.df2_range[0] + 1;
  add(
    results,
    'w72.q4 df grid size',
    q4.statistic === PUBLISHED_GEO_F && q4.df1_range[0] === 1 && q4.df1_range[1] === 10
      && q4.df2_range[0] === 1 && q4.df2_range[1] === 60
      && q4.pairs_checked === 600 && df1Span * df2Span === q4.pairs_checked,
    `pairs=${q4.pairs_checked}`,
  );
  const hit = q4.p_band_hits[0];
  add(
    results,
    'w72.q4 single printed-p hit at df (10, 13)',
    q4.p_band_hits.length === 1 && hit !== undefined
      && hit.df1 === 10 && hit.df2 === 13
      && Math.abs(hit.p - PUBLISHED_GEO_P) <= P_HALF,
    hit === undefined ? 'no hit' : `df=(${hit.df1},${hit.df2}) p=${hit.p}`,
  );
  add(
    results,
    'w72.q4 p at printed df (2, 10) equals closed form',
    close(q4.p_at_printed_df_2_10, closedFormF2(q4.statistic, 10), 1e-15)
      && Math.abs(q4.p_at_printed_df_2_10 - PUBLISHED_GEO_P) > P_HALF,
    `p=${q4.p_at_printed_df_2_10}`,
  );
  add(
    results,
    'w72.q4 F solving p=.439 at df (2, 10) equals closed-form inverse',
    close(q4.F_for_printed_p_at_df_2_10, inverseClosedFormF2(PUBLISHED_GEO_P, 10), 1e-9),
    `F=${q4.F_for_printed_p_at_df_2_10}`,
  );
  add(results, 'w72.warning present', receipt.warning.length > 0, `${receipt.warning.length} chars`);
  return results;
}

export function checkCrossReceipts(guard: MetricGuardReceipt, w72: W72Receipt): CheckResult[] {
  const results: CheckResult[] = [];
  add(
    results,
    'cross: W72 q4 p(1.08; 2,10) equals metric-guard recomputed p',
    w72.q4_df_grid_scan.p_at_printed_df_2_10 === guard.w67_geo_printed_p.recomputed_p,
    `w72=${w72.q4_df_grid_scan.p_at_printed_df_2_10} guard=${guard.w67_geo_printed_p.recomputed_p}`,
  );
  add(
    results,
    'cross: W72 printed statistic equals metric-guard GEO F',
    w72.q4_df_grid_scan.statistic === guard.w67_geo_printed_p.F,
    `w72=${w72.q4_df_grid_scan.statistic} guard=${guard.w67_geo_printed_p.F}`,
  );
  return results;
}

function checkInputHash(repoRoot: string, key: string, input: W72Input): CheckResult {
  try {
    const bytes = readFileSync(resolve(repoRoot, input.path));
    const digest = createHash('sha256').update(bytes).digest('hex');
    const ok = bytes.byteLength === input.bytes && digest === input.sha256;
    return {
      name: `w72.input ${key} sha256`,
      ok,
      detail: ok ? `${input.path} ${digest.slice(0, 12)} (${bytes.byteLength} B)` : `digest/bytes mismatch for ${input.path}`,
    };
  } catch (error) {
    const message = error instanceof Error ? error.message : String(error);
    return { name: `w72.input ${key} sha256`, ok: false, detail: `cannot read ${input.path}: ${message}` };
  }
}

export function checkW72InputHashes(receipt: W72Receipt, repoRoot: string): CheckResult[] {
  return Object.entries(receipt.inputs).map(([key, input]) => checkInputHash(repoRoot, key, input));
}

export interface ConsoleReport {
  guard: MetricGuardReceipt;
  w72: W72Receipt;
  checks: CheckResult[];
  ok: boolean;
}

export function runChecks(
  guard: MetricGuardReceipt,
  w72: W72Receipt,
  options: { repoRoot?: string } = {},
): ConsoleReport {
  const checks: CheckResult[] = [];
  checks.push(...checkMetricGuard(guard));
  checks.push(...checkW72(w72));
  checks.push(...checkCrossReceipts(guard, w72));
  if (options.repoRoot !== undefined) {
    checks.push(...checkW72InputHashes(w72, options.repoRoot));
  }
  return {
    guard,
    w72,
    checks,
    ok: checks.every((check) => check.ok),
  };
}
