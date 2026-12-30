/**
 * Strict runtime validators for the committed EPISTEME P77 JSON receipts.
 *
 * No dependencies: every field is checked by hand and returned as a typed
 * interface. A violation throws SchemaError naming the JSON path, so the CLI
 * and tests can reject a malformed receipt before any numeric check runs.
 */
export type JsonValue =
  | null
  | boolean
  | number
  | string
  | JsonValue[]
  | { [key: string]: JsonValue };

export class SchemaError extends Error {
  readonly path: string;

  constructor(path: string, message: string) {
    super(`${path}: ${message}`);
    this.name = 'SchemaError';
    this.path = path;
  }
}

function fail(path: string, message: string): never {
  throw new SchemaError(path, message);
}

type JsonObject = { [key: string]: JsonValue };

function objectAt(value: JsonValue | undefined, path: string): JsonObject {
  if (value === undefined) fail(path, 'missing value');
  if (value === null || typeof value !== 'object' || Array.isArray(value)) {
    fail(path, 'expected object');
  }
  return value;
}

function arrayAt(value: JsonValue | undefined, path: string): JsonValue[] {
  if (value === undefined) fail(path, 'missing value');
  if (!Array.isArray(value)) fail(path, 'expected array');
  return value;
}

function elementAt(array: JsonValue[], index: number, path: string): JsonValue {
  const value = array[index];
  if (value === undefined) fail(`${path}[${index}]`, 'missing element');
  return value;
}

function stringAt(value: JsonValue | undefined, path: string): string {
  if (value === undefined) fail(path, 'missing value');
  if (typeof value !== 'string') fail(path, 'expected string');
  return value;
}

function numberAt(value: JsonValue | undefined, path: string): number {
  if (value === undefined) fail(path, 'missing value');
  if (typeof value !== 'number') fail(path, 'expected number');
  if (!Number.isFinite(value)) fail(path, 'expected finite number');
  return value;
}

function integerAt(value: JsonValue | undefined, path: string): number {
  const number = numberAt(value, path);
  if (!Number.isInteger(number)) fail(path, 'expected integer');
  return number;
}

function booleanAt(value: JsonValue | undefined, path: string): boolean {
  if (value === undefined) fail(path, 'missing value');
  if (typeof value !== 'boolean') fail(path, 'expected boolean');
  return value;
}

function rawField(object: JsonObject, key: string, path: string): JsonValue {
  if (!Object.prototype.hasOwnProperty.call(object, key)) {
    fail(path, `missing field ${key}`);
  }
  const value = object[key];
  if (value === undefined) fail(`${path}.${key}`, 'missing value');
  return value;
}

function numberArrayAt(value: JsonValue | undefined, path: string): number[] {
  return arrayAt(value, path).map((item, index) => numberAt(item, `${path}[${index}]`));
}

function stringArrayAt(value: JsonValue | undefined, path: string): string[] {
  return arrayAt(value, path).map((item, index) => stringAt(item, `${path}[${index}]`));
}

function pairAt(value: JsonValue | undefined, path: string): [number, number] {
  const array = arrayAt(value, path);
  if (array.length !== 2) fail(path, 'expected exactly two numbers');
  return [
    numberAt(elementAt(array, 0, path), `${path}[0]`),
    numberAt(elementAt(array, 1, path), `${path}[1]`),
  ];
}

function recordAt<T>(
  value: JsonValue | undefined,
  path: string,
  parse: (item: JsonValue, itemPath: string) => T,
): Record<string, T> {
  const object = objectAt(value, path);
  const out: Record<string, T> = {};
  for (const key of Object.keys(object)) {
    out[key] = parse(rawField(object, key, path), `${path}.${key}`);
  }
  return out;
}

// ------------------------------------------------------------ metric guards

export interface GuardedRatio {
  name: string;
  numerator: number;
  denominator: number;
  value: number | null;
  defined: boolean;
  flag: string | null;
}

export interface ClassificationMetrics {
  tp: number;
  fp: number;
  fn: number;
  precision: GuardedRatio;
  recall: GuardedRatio;
  f1: GuardedRatio;
}

export interface DuplicateReport {
  total: number;
  distinct: number;
  duplicates: number;
  duplicate_rate: number;
  repeated_groups: number;
  largest_repeat: number;
}

export interface FTailCrosscheck {
  F: number;
  df1: number;
  df2: number;
  p_general: number;
  p_closed_form_df1_2: number;
  abs_delta: number;
  agree: boolean;
}

export interface FPrintedP {
  F: number;
  df1: number;
  df2: number;
  reported_p: number;
  recomputed_p: number;
  p_range_allowing_F_rounding: [number, number];
  p_range_allowing_reported_p_rounding: [number, number];
  consistent_after_both_roundings: boolean;
  discrepancy: boolean;
}

export interface WilsonInterval {
  successes: number;
  n: number;
  confidence: number;
  z: number;
  point: number;
  lower: number;
  upper: number;
}

export interface SeedVarianceSummary {
  n: number;
  mean: number;
  sd: number;
  min: number;
  max: number;
  spread: number;
  standard_error: number;
  claimed_delta: number;
  delta_exceeds_spread: boolean;
}

export interface PromptSensitivitySpread {
  n_rows: number;
  spreads: number[];
  max_spread: number;
  median_spread: number;
  threshold: number;
  n_at_or_above_threshold: number;
  fraction_at_or_above_threshold: number;
}

export interface MetricGuardReceipt {
  module: string;
  undefined_zero_recall: GuardedRatio;
  classification_zero_support: ClassificationMetrics;
  w67_biosample_duplicate_fixture: DuplicateReport;
  w67_f_tail_df1_2_crosscheck: FTailCrosscheck;
  w67_geo_printed_p: FPrintedP;
  w67_biosample_printed_p: FPrintedP;
  wilson_lab004: Record<string, WilsonInterval>;
  seed_variance_fixture: SeedVarianceSummary;
  prompt_sensitivity_fixture: PromptSensitivitySpread;
  four_stage_separation: Record<string, string>;
  eight_stage_research_loop: string[];
}

function guardedRatioAt(value: JsonValue | undefined, path: string): GuardedRatio {
  const object = objectAt(value, path);
  const rawValue = rawField(object, 'value', path);
  const rawFlag = rawField(object, 'flag', path);
  return {
    name: stringAt(rawField(object, 'name', path), `${path}.name`),
    numerator: numberAt(rawField(object, 'numerator', path), `${path}.numerator`),
    denominator: numberAt(rawField(object, 'denominator', path), `${path}.denominator`),
    value: rawValue === null ? null : numberAt(rawValue, `${path}.value`),
    defined: booleanAt(rawField(object, 'defined', path), `${path}.defined`),
    flag: rawFlag === null ? null : stringAt(rawFlag, `${path}.flag`),
  };
}

function classificationAt(value: JsonValue | undefined, path: string): ClassificationMetrics {
  const object = objectAt(value, path);
  return {
    tp: integerAt(rawField(object, 'tp', path), `${path}.tp`),
    fp: integerAt(rawField(object, 'fp', path), `${path}.fp`),
    fn: integerAt(rawField(object, 'fn', path), `${path}.fn`),
    precision: guardedRatioAt(rawField(object, 'precision', path), `${path}.precision`),
    recall: guardedRatioAt(rawField(object, 'recall', path), `${path}.recall`),
    f1: guardedRatioAt(rawField(object, 'f1', path), `${path}.f1`),
  };
}

function duplicateReportAt(value: JsonValue | undefined, path: string): DuplicateReport {
  const object = objectAt(value, path);
  return {
    total: integerAt(rawField(object, 'total', path), `${path}.total`),
    distinct: integerAt(rawField(object, 'distinct', path), `${path}.distinct`),
    duplicates: integerAt(rawField(object, 'duplicates', path), `${path}.duplicates`),
    duplicate_rate: numberAt(rawField(object, 'duplicate_rate', path), `${path}.duplicate_rate`),
    repeated_groups: integerAt(rawField(object, 'repeated_groups', path), `${path}.repeated_groups`),
    largest_repeat: integerAt(rawField(object, 'largest_repeat', path), `${path}.largest_repeat`),
  };
}

function fTailCrosscheckAt(value: JsonValue | undefined, path: string): FTailCrosscheck {
  const object = objectAt(value, path);
  return {
    F: numberAt(rawField(object, 'F', path), `${path}.F`),
    df1: numberAt(rawField(object, 'df1', path), `${path}.df1`),
    df2: numberAt(rawField(object, 'df2', path), `${path}.df2`),
    p_general: numberAt(rawField(object, 'p_general', path), `${path}.p_general`),
    p_closed_form_df1_2: numberAt(
      rawField(object, 'p_closed_form_df1_2', path),
      `${path}.p_closed_form_df1_2`,
    ),
    abs_delta: numberAt(rawField(object, 'abs_delta', path), `${path}.abs_delta`),
    agree: booleanAt(rawField(object, 'agree', path), `${path}.agree`),
  };
}

function fPrintedPAt(value: JsonValue | undefined, path: string): FPrintedP {
  const object = objectAt(value, path);
  return {
    F: numberAt(rawField(object, 'F', path), `${path}.F`),
    df1: numberAt(rawField(object, 'df1', path), `${path}.df1`),
    df2: numberAt(rawField(object, 'df2', path), `${path}.df2`),
    reported_p: numberAt(rawField(object, 'reported_p', path), `${path}.reported_p`),
    recomputed_p: numberAt(rawField(object, 'recomputed_p', path), `${path}.recomputed_p`),
    p_range_allowing_F_rounding: pairAt(
      rawField(object, 'p_range_allowing_F_rounding', path),
      `${path}.p_range_allowing_F_rounding`,
    ),
    p_range_allowing_reported_p_rounding: pairAt(
      rawField(object, 'p_range_allowing_reported_p_rounding', path),
      `${path}.p_range_allowing_reported_p_rounding`,
    ),
    consistent_after_both_roundings: booleanAt(
      rawField(object, 'consistent_after_both_roundings', path),
      `${path}.consistent_after_both_roundings`,
    ),
    discrepancy: booleanAt(rawField(object, 'discrepancy', path), `${path}.discrepancy`),
  };
}

function wilsonIntervalAt(value: JsonValue | undefined, path: string): WilsonInterval {
  const object = objectAt(value, path);
  return {
    successes: integerAt(rawField(object, 'successes', path), `${path}.successes`),
    n: integerAt(rawField(object, 'n', path), `${path}.n`),
    confidence: numberAt(rawField(object, 'confidence', path), `${path}.confidence`),
    z: numberAt(rawField(object, 'z', path), `${path}.z`),
    point: numberAt(rawField(object, 'point', path), `${path}.point`),
    lower: numberAt(rawField(object, 'lower', path), `${path}.lower`),
    upper: numberAt(rawField(object, 'upper', path), `${path}.upper`),
  };
}

function seedVarianceAt(value: JsonValue | undefined, path: string): SeedVarianceSummary {
  const object = objectAt(value, path);
  return {
    n: integerAt(rawField(object, 'n', path), `${path}.n`),
    mean: numberAt(rawField(object, 'mean', path), `${path}.mean`),
    sd: numberAt(rawField(object, 'sd', path), `${path}.sd`),
    min: numberAt(rawField(object, 'min', path), `${path}.min`),
    max: numberAt(rawField(object, 'max', path), `${path}.max`),
    spread: numberAt(rawField(object, 'spread', path), `${path}.spread`),
    standard_error: numberAt(rawField(object, 'standard_error', path), `${path}.standard_error`),
    claimed_delta: numberAt(rawField(object, 'claimed_delta', path), `${path}.claimed_delta`),
    delta_exceeds_spread: booleanAt(
      rawField(object, 'delta_exceeds_spread', path),
      `${path}.delta_exceeds_spread`,
    ),
  };
}

function promptSensitivityAt(value: JsonValue | undefined, path: string): PromptSensitivitySpread {
  const object = objectAt(value, path);
  return {
    n_rows: integerAt(rawField(object, 'n_rows', path), `${path}.n_rows`),
    spreads: numberArrayAt(rawField(object, 'spreads', path), `${path}.spreads`),
    max_spread: numberAt(rawField(object, 'max_spread', path), `${path}.max_spread`),
    median_spread: numberAt(rawField(object, 'median_spread', path), `${path}.median_spread`),
    threshold: numberAt(rawField(object, 'threshold', path), `${path}.threshold`),
    n_at_or_above_threshold: integerAt(
      rawField(object, 'n_at_or_above_threshold', path),
      `${path}.n_at_or_above_threshold`,
    ),
    fraction_at_or_above_threshold: numberAt(
      rawField(object, 'fraction_at_or_above_threshold', path),
      `${path}.fraction_at_or_above_threshold`,
    ),
  };
}

const GUARD_KEYS = [
  'module',
  'undefined_zero_recall',
  'classification_zero_support',
  'w67_biosample_duplicate_fixture',
  'w67_f_tail_df1_2_crosscheck',
  'w67_geo_printed_p',
  'w67_biosample_printed_p',
  'wilson_lab004',
  'seed_variance_fixture',
  'prompt_sensitivity_fixture',
  'four_stage_separation',
  'eight_stage_research_loop',
] as const;

export function parseMetricGuardReceipt(value: JsonValue): MetricGuardReceipt {
  const object = objectAt(value, '$');
  for (const key of Object.keys(object)) {
    if (!(GUARD_KEYS as readonly string[]).includes(key)) {
      fail('$', `unknown field ${key}`);
    }
  }
  for (const key of GUARD_KEYS) {
    if (!Object.prototype.hasOwnProperty.call(object, key)) fail('$', `missing field ${key}`);
  }
  const loop = stringArrayAt(
    rawField(object, 'eight_stage_research_loop', '$'),
    `$.eight_stage_research_loop`,
  );
  return {
    module: stringAt(rawField(object, 'module', '$'), '$.module'),
    undefined_zero_recall: guardedRatioAt(
      rawField(object, 'undefined_zero_recall', '$'),
      '$.undefined_zero_recall',
    ),
    classification_zero_support: classificationAt(
      rawField(object, 'classification_zero_support', '$'),
      '$.classification_zero_support',
    ),
    w67_biosample_duplicate_fixture: duplicateReportAt(
      rawField(object, 'w67_biosample_duplicate_fixture', '$'),
      '$.w67_biosample_duplicate_fixture',
    ),
    w67_f_tail_df1_2_crosscheck: fTailCrosscheckAt(
      rawField(object, 'w67_f_tail_df1_2_crosscheck', '$'),
      '$.w67_f_tail_df1_2_crosscheck',
    ),
    w67_geo_printed_p: fPrintedPAt(rawField(object, 'w67_geo_printed_p', '$'), '$.w67_geo_printed_p'),
    w67_biosample_printed_p: fPrintedPAt(
      rawField(object, 'w67_biosample_printed_p', '$'),
      '$.w67_biosample_printed_p',
    ),
    wilson_lab004: recordAt(rawField(object, 'wilson_lab004', '$'), '$.wilson_lab004', wilsonIntervalAt),
    seed_variance_fixture: seedVarianceAt(
      rawField(object, 'seed_variance_fixture', '$'),
      '$.seed_variance_fixture',
    ),
    prompt_sensitivity_fixture: promptSensitivityAt(
      rawField(object, 'prompt_sensitivity_fixture', '$'),
      '$.prompt_sensitivity_fixture',
    ),
    four_stage_separation: recordAt(
      rawField(object, 'four_stage_separation', '$'),
      '$.four_stage_separation',
      stringAt,
    ),
    eight_stage_research_loop: loop,
  };
}

// ------------------------------------------------------------ W72 receipt

export interface W72RepositoryReplication {
  fields_compared: number;
  max_abs_delta: number;
  mismatches: string[];
}

export interface W72CombinedMacro {
  fields_compared: number;
  max_abs_delta: number;
  mismatches: string[];
}

export interface W72MatrixCopy {
  row_permutation_w55_index_for_each_w68_row: number[];
  rows_matched: number;
  distinct_rows: boolean;
}

export interface W72Q1 {
  repositories: Record<string, W72RepositoryReplication>;
  combined_macro: W72CombinedMacro;
  w68_matrix_copy: W72MatrixCopy;
}

export interface W72SourceOverviewRow {
  repository: string;
  metric: string;
  max_abs_delta: number;
}

export interface W72Q2 {
  w55_columns_with_different_row_order: number;
  w55_columns_total: number;
  source_vs_overview: W72SourceOverviewRow[];
  source_vs_overview_max_abs_delta: number;
  geo_recall_permutations: {
    permutations_checked: number;
    max_abs_delta: number;
    invariant: boolean;
  };
}

export interface W72SubsetRecord {
  ordering: string;
  repository: string;
  metric: string;
  rows: number[];
  n: number;
  F: number;
  p: number;
  abs_F_delta: number;
}

export interface W72Q3 {
  matrices_scanned: number;
  blocks_total: number;
  non_estimable_blocks: number;
  f_band_hits: number;
  p_band_hits: number;
  both_band_hits: number;
  hits: W72SubsetRecord[];
  closest_to_f: W72SubsetRecord | null;
}

export interface W72DfGridHit {
  df1: number;
  df2: number;
  p: number;
}

export interface W72Q4 {
  statistic: number;
  df1_range: [number, number];
  df2_range: [number, number];
  pairs_checked: number;
  p_band_hits: W72DfGridHit[];
  p_at_printed_df_2_10: number;
  F_for_printed_p_at_df_2_10: number;
}

export interface W72Input {
  path: string;
  bytes: number;
  sha256: string;
}

export interface W72Receipt {
  court: string;
  date: string;
  role: string;
  base_head: string;
  scope: string;
  inputs: Record<string, W72Input>;
  q1_receipt_only_replication: W72Q1;
  q2_row_order_invariance: W72Q2;
  q3_subset_scan: W72Q3;
  q4_df_grid_scan: W72Q4;
  gap_register: { total: number; F: number; A: number; B: number; changed: boolean };
  warning: string;
}

function repositoryReplicationAt(value: JsonValue | undefined, path: string): W72RepositoryReplication {
  const object = objectAt(value, path);
  return {
    fields_compared: integerAt(rawField(object, 'fields_compared', path), `${path}.fields_compared`),
    max_abs_delta: numberAt(rawField(object, 'max_abs_delta', path), `${path}.max_abs_delta`),
    mismatches: stringArrayAt(rawField(object, 'mismatches', path), `${path}.mismatches`),
  };
}

function combinedMacroAt(value: JsonValue | undefined, path: string): W72CombinedMacro {
  const object = objectAt(value, path);
  return {
    fields_compared: integerAt(rawField(object, 'fields_compared', path), `${path}.fields_compared`),
    max_abs_delta: numberAt(rawField(object, 'max_abs_delta', path), `${path}.max_abs_delta`),
    mismatches: stringArrayAt(rawField(object, 'mismatches', path), `${path}.mismatches`),
  };
}

function subsetRecordAt(value: JsonValue | undefined, path: string): W72SubsetRecord {
  const object = objectAt(value, path);
  return {
    ordering: stringAt(rawField(object, 'ordering', path), `${path}.ordering`),
    repository: stringAt(rawField(object, 'repository', path), `${path}.repository`),
    metric: stringAt(rawField(object, 'metric', path), `${path}.metric`),
    rows: numberArrayAt(rawField(object, 'rows', path), `${path}.rows`),
    n: integerAt(rawField(object, 'n', path), `${path}.n`),
    F: numberAt(rawField(object, 'F', path), `${path}.F`),
    p: numberAt(rawField(object, 'p', path), `${path}.p`),
    abs_F_delta: numberAt(rawField(object, 'abs_F_delta', path), `${path}.abs_F_delta`),
  };
}

function inputAt(value: JsonValue | undefined, path: string): W72Input {
  const object = objectAt(value, path);
  return {
    path: stringAt(rawField(object, 'path', path), `${path}.path`),
    bytes: integerAt(rawField(object, 'bytes', path), `${path}.bytes`),
    sha256: stringAt(rawField(object, 'sha256', path), `${path}.sha256`),
  };
}

export function parseW72Receipt(value: JsonValue): W72Receipt {
  const object = objectAt(value, '$');
  const q1Object = objectAt(rawField(object, 'q1_receipt_only_replication', '$'), '$.q1_receipt_only_replication');
  const copyObject = objectAt(
    rawField(q1Object, 'w68_matrix_copy', '$.q1_receipt_only_replication'),
    '$.q1_receipt_only_replication.w68_matrix_copy',
  );
  const q2Object = objectAt(rawField(object, 'q2_row_order_invariance', '$'), '$.q2_row_order_invariance');
  const permutationsObject = objectAt(
    rawField(q2Object, 'geo_recall_permutations', '$.q2_row_order_invariance'),
    '$.q2_row_order_invariance.geo_recall_permutations',
  );
  const q3Object = objectAt(rawField(object, 'q3_subset_scan', '$'), '$.q3_subset_scan');
  const rawClosest = rawField(q3Object, 'closest_to_f', '$.q3_subset_scan');
  const q4Object = objectAt(rawField(object, 'q4_df_grid_scan', '$'), '$.q4_df_grid_scan');
  const gapObject = objectAt(rawField(object, 'gap_register', '$'), '$.gap_register');
  return {
    court: stringAt(rawField(object, 'court', '$'), '$.court'),
    date: stringAt(rawField(object, 'date', '$'), '$.date'),
    role: stringAt(rawField(object, 'role', '$'), '$.role'),
    base_head: stringAt(rawField(object, 'base_head', '$'), '$.base_head'),
    scope: stringAt(rawField(object, 'scope', '$'), '$.scope'),
    inputs: recordAt(rawField(object, 'inputs', '$'), '$.inputs', inputAt),
    q1_receipt_only_replication: {
      repositories: recordAt(
        rawField(q1Object, 'repositories', '$.q1_receipt_only_replication'),
        '$.q1_receipt_only_replication.repositories',
        repositoryReplicationAt,
      ),
      combined_macro: combinedMacroAt(
        rawField(q1Object, 'combined_macro', '$.q1_receipt_only_replication'),
        '$.q1_receipt_only_replication.combined_macro',
      ),
      w68_matrix_copy: {
        row_permutation_w55_index_for_each_w68_row: numberArrayAt(
          rawField(copyObject, 'row_permutation_w55_index_for_each_w68_row', '$.q1_receipt_only_replication.w68_matrix_copy'),
          '$.q1_receipt_only_replication.w68_matrix_copy.row_permutation_w55_index_for_each_w68_row',
        ),
        rows_matched: integerAt(
          rawField(copyObject, 'rows_matched', '$.q1_receipt_only_replication.w68_matrix_copy'),
          '$.q1_receipt_only_replication.w68_matrix_copy.rows_matched',
        ),
        distinct_rows: booleanAt(
          rawField(copyObject, 'distinct_rows', '$.q1_receipt_only_replication.w68_matrix_copy'),
          '$.q1_receipt_only_replication.w68_matrix_copy.distinct_rows',
        ),
      },
    },
    q2_row_order_invariance: {
      w55_columns_with_different_row_order: integerAt(
        rawField(q2Object, 'w55_columns_with_different_row_order', '$.q2_row_order_invariance'),
        '$.q2_row_order_invariance.w55_columns_with_different_row_order',
      ),
      w55_columns_total: integerAt(
        rawField(q2Object, 'w55_columns_total', '$.q2_row_order_invariance'),
        '$.q2_row_order_invariance.w55_columns_total',
      ),
      source_vs_overview: arrayAt(
        rawField(q2Object, 'source_vs_overview', '$.q2_row_order_invariance'),
        '$.q2_row_order_invariance.source_vs_overview',
      ).map((item, index) => {
        const path = `$.q2_row_order_invariance.source_vs_overview[${index}]`;
        const row = objectAt(item, path);
        return {
          repository: stringAt(rawField(row, 'repository', path), `${path}.repository`),
          metric: stringAt(rawField(row, 'metric', path), `${path}.metric`),
          max_abs_delta: numberAt(rawField(row, 'max_abs_delta', path), `${path}.max_abs_delta`),
        };
      }),
      source_vs_overview_max_abs_delta: numberAt(
        rawField(q2Object, 'source_vs_overview_max_abs_delta', '$.q2_row_order_invariance'),
        '$.q2_row_order_invariance.source_vs_overview_max_abs_delta',
      ),
      geo_recall_permutations: {
        permutations_checked: integerAt(
          rawField(permutationsObject, 'permutations_checked', '$.q2_row_order_invariance.geo_recall_permutations'),
          '$.q2_row_order_invariance.geo_recall_permutations.permutations_checked',
        ),
        max_abs_delta: numberAt(
          rawField(permutationsObject, 'max_abs_delta', '$.q2_row_order_invariance.geo_recall_permutations'),
          '$.q2_row_order_invariance.geo_recall_permutations.max_abs_delta',
        ),
        invariant: booleanAt(
          rawField(permutationsObject, 'invariant', '$.q2_row_order_invariance.geo_recall_permutations'),
          '$.q2_row_order_invariance.geo_recall_permutations.invariant',
        ),
      },
    },
    q3_subset_scan: {
      matrices_scanned: integerAt(rawField(q3Object, 'matrices_scanned', '$.q3_subset_scan'), '$.q3_subset_scan.matrices_scanned'),
      blocks_total: integerAt(rawField(q3Object, 'blocks_total', '$.q3_subset_scan'), '$.q3_subset_scan.blocks_total'),
      non_estimable_blocks: integerAt(
        rawField(q3Object, 'non_estimable_blocks', '$.q3_subset_scan'),
        '$.q3_subset_scan.non_estimable_blocks',
      ),
      f_band_hits: integerAt(rawField(q3Object, 'f_band_hits', '$.q3_subset_scan'), '$.q3_subset_scan.f_band_hits'),
      p_band_hits: integerAt(rawField(q3Object, 'p_band_hits', '$.q3_subset_scan'), '$.q3_subset_scan.p_band_hits'),
      both_band_hits: integerAt(rawField(q3Object, 'both_band_hits', '$.q3_subset_scan'), '$.q3_subset_scan.both_band_hits'),
      hits: arrayAt(rawField(q3Object, 'hits', '$.q3_subset_scan'), '$.q3_subset_scan.hits').map(
        (item, index) => subsetRecordAt(item, `$.q3_subset_scan.hits[${index}]`),
      ),
      closest_to_f: rawClosest === null ? null : subsetRecordAt(rawClosest, '$.q3_subset_scan.closest_to_f'),
    },
    q4_df_grid_scan: {
      statistic: numberAt(rawField(q4Object, 'statistic', '$.q4_df_grid_scan'), '$.q4_df_grid_scan.statistic'),
      df1_range: pairAt(rawField(q4Object, 'df1_range', '$.q4_df_grid_scan'), '$.q4_df_grid_scan.df1_range'),
      df2_range: pairAt(rawField(q4Object, 'df2_range', '$.q4_df_grid_scan'), '$.q4_df_grid_scan.df2_range'),
      pairs_checked: integerAt(rawField(q4Object, 'pairs_checked', '$.q4_df_grid_scan'), '$.q4_df_grid_scan.pairs_checked'),
      p_band_hits: arrayAt(
        rawField(q4Object, 'p_band_hits', '$.q4_df_grid_scan'),
        '$.q4_df_grid_scan.p_band_hits',
      ).map((item, index) => {
        const path = `$.q4_df_grid_scan.p_band_hits[${index}]`;
        const hit = objectAt(item, path);
        return {
          df1: integerAt(rawField(hit, 'df1', path), `${path}.df1`),
          df2: integerAt(rawField(hit, 'df2', path), `${path}.df2`),
          p: numberAt(rawField(hit, 'p', path), `${path}.p`),
        };
      }),
      p_at_printed_df_2_10: numberAt(
        rawField(q4Object, 'p_at_printed_df_2_10', '$.q4_df_grid_scan'),
        '$.q4_df_grid_scan.p_at_printed_df_2_10',
      ),
      F_for_printed_p_at_df_2_10: numberAt(
        rawField(q4Object, 'F_for_printed_p_at_df_2_10', '$.q4_df_grid_scan'),
        '$.q4_df_grid_scan.F_for_printed_p_at_df_2_10',
      ),
    },
    gap_register: {
      total: integerAt(rawField(gapObject, 'total', '$.gap_register'), '$.gap_register.total'),
      F: integerAt(rawField(gapObject, 'F', '$.gap_register'), '$.gap_register.F'),
      A: integerAt(rawField(gapObject, 'A', '$.gap_register'), '$.gap_register.A'),
      B: integerAt(rawField(gapObject, 'B', '$.gap_register'), '$.gap_register.B'),
      changed: booleanAt(rawField(gapObject, 'changed', '$.gap_register'), '$.gap_register.changed'),
    },
    warning: stringAt(rawField(object, 'warning', '$'), '$.warning'),
  };
}
