import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import {
  checkCrossReceipts,
  checkMetricGuard,
  checkW72,
  checkW72InputHashes,
  closedFormF2,
  inverseClosedFormF2,
  runChecks,
} from '../src/checks.js';
import { runCli } from '../src/cli.js';
import { escapeHtml, renderReport } from '../src/report.js';
import type { JsonValue } from '../src/schema.js';
import { parseMetricGuardReceipt, parseW72Receipt, SchemaError } from '../src/schema.js';

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = resolve(HERE, '../../..');
const ANALYSIS = join(REPO_ROOT, 'analysis');
const CLI = join(REPO_ROOT, 'console', 'dist', 'src', 'cli.js');

function readJson(path: string): JsonValue {
  return JSON.parse(readFileSync(path, 'utf8')) as JsonValue;
}

function guardJson(): JsonValue {
  return readJson(join(ANALYSIS, 'p77_metric_guard_receipt.json'));
}

function w72Json(): JsonValue {
  return readJson(join(ANALYSIS, 'p77_w72_receipt_only_replication_receipt.json'));
}

function clone<T>(value: T): T {
  return JSON.parse(JSON.stringify(value)) as T;
}

test('schema accepts the committed guard and W72 receipts', () => {
  const guard = parseMetricGuardReceipt(guardJson());
  assert.equal(guard.module, 'analysis/p77_metric_guards.py');
  assert.equal(guard.undefined_zero_recall.value, null);
  const w72 = parseW72Receipt(w72Json());
  assert.equal(w72.court, 'EPISTEME-P77-W72');
  assert.equal(w72.q3_subset_scan.blocks_total, 684);
});

test('schema rejects wrong types, missing fields and unknown guard fields', () => {
  const badType = clone(guardJson()) as Record<string, JsonValue>;
  const duplicate = badType['w67_biosample_duplicate_fixture'];
  assert.ok(duplicate !== null && typeof duplicate === 'object' && !Array.isArray(duplicate));
  duplicate['total'] = '2400';
  assert.throws(() => parseMetricGuardReceipt(badType), (error: unknown) =>
    error instanceof SchemaError && error.path.endsWith('w67_biosample_duplicate_fixture.total'));

  const missing = clone(guardJson()) as Record<string, JsonValue>;
  delete missing['eight_stage_research_loop'];
  assert.throws(() => parseMetricGuardReceipt(missing), /missing field eight_stage_research_loop/);

  const unknown = clone(guardJson()) as Record<string, JsonValue>;
  unknown['surprise'] = 1;
  assert.throws(() => parseMetricGuardReceipt(unknown), /unknown field surprise/);

  const nonFinite = clone(guardJson()) as Record<string, JsonValue>;
  const wilson = nonFinite['wilson_lab004'] as Record<string, Record<string, JsonValue>>;
  const interval = wilson['19_of_20'] as Record<string, JsonValue>;
  interval['lower'] = Number.POSITIVE_INFINITY;
  assert.throws(() => parseMetricGuardReceipt(nonFinite), /expected finite number/);

  const badW72 = clone(w72Json()) as Record<string, JsonValue>;
  const q2 = badW72['q2_row_order_invariance'] as Record<string, JsonValue>;
  q2['geo_recall_permutations'] = null;
  assert.throws(() => parseW72Receipt(badW72), /expected object/);
});

test('all internal checks pass on the committed receipts', () => {
  const guard = parseMetricGuardReceipt(guardJson());
  const w72 = parseW72Receipt(w72Json());
  const report = runChecks(guard, w72, { repoRoot: REPO_ROOT });
  const failed = report.checks.filter((check) => !check.ok);
  assert.deepEqual(failed, []);
  assert.equal(report.ok, true);
  assert.ok(report.checks.length > 30);
  assert.deepEqual(checkCrossReceipts(guard, w72).filter((check) => !check.ok), []);
  assert.deepEqual(checkW72InputHashes(w72, REPO_ROOT).filter((check) => !check.ok), []);
  assert.equal(checkW72InputHashes(w72, REPO_ROOT).length, 3);
});

test('tampered receipt values fail the recomputation checks', () => {
  const guard = parseMetricGuardReceipt(guardJson());
  const brokenGuard = clone(guard);
  brokenGuard.w67_biosample_duplicate_fixture.duplicates = 90;
  assert.ok(checkMetricGuard(brokenGuard).some((check) => !check.ok));

  const brokenWilson = clone(guard);
  const interval = brokenWilson.wilson_lab004['19_of_20'];
  assert.ok(interval !== undefined);
  interval.lower = 0.5;
  assert.ok(checkMetricGuard(brokenWilson).some((check) => !check.ok));

  const w72 = parseW72Receipt(w72Json());
  const brokenW72 = clone(w72);
  brokenW72.q2_row_order_invariance.geo_recall_permutations.permutations_checked = 719;
  assert.ok(checkW72(brokenW72).some((check) => !check.ok));

  const brokenGrid = clone(w72);
  brokenGrid.q4_df_grid_scan.p_band_hits = [];
  assert.ok(checkW72(brokenGrid).some((check) => !check.ok));

  assert.ok(checkW72InputHashes(w72, ANALYSIS).some((check) => !check.ok));
});

test('closed-form F(2, df2) helpers agree with the receipts', () => {
  assert.ok(Math.abs(closedFormF2(1.08, 10) - 0.3761249346716249) < 1e-15);
  assert.ok(Math.abs(closedFormF2(27.68, 10) - 8.383778242804631e-05) < 1e-15);
  assert.ok(Math.abs(inverseClosedFormF2(0.439, 10) - 0.8949089325396309) < 1e-9);
  const w72 = parseW72Receipt(w72Json());
  assert.ok(Math.abs(w72.q4_df_grid_scan.F_for_printed_p_at_df_2_10 - inverseClosedFormF2(0.439, 10)) < 1e-9);
});

test('report renders deterministic HTML and escapes untrusted text', () => {
  const guard = parseMetricGuardReceipt(guardJson());
  const w72 = parseW72Receipt(w72Json());
  const report = runChecks(guard, w72, { repoRoot: REPO_ROOT });
  const html = renderReport(report);
  assert.ok(html.includes('ALL CHECKS PASS'));
  assert.ok(html.includes('720 permutations'));
  assert.ok(html.includes('684 blocks, 0 hits'));
  assert.equal(html, renderReport(report));
  assert.equal(escapeHtml('<script>"a&b"</script>'), '&lt;script&gt;&quot;a&amp;b&quot;&lt;/script&gt;');
  const injected = clone(w72);
  injected.warning = '<img src=x onerror=alert(1)>';
  assert.ok(!renderReport(runChecks(guard, injected)).includes('<img src=x'));
});

test('CLI exits 0 with --json and --html on the committed receipts', () => {
  const jsonRun = spawnSync(process.execPath, [CLI, '--json'], { encoding: 'utf8' });
  assert.equal(jsonRun.status, 0, jsonRun.stderr);
  const payload = JSON.parse(jsonRun.stdout) as { ok: boolean; passed: number; failed: number };
  assert.equal(payload.ok, true);
  assert.equal(payload.failed, 0);
  assert.ok(payload.passed > 30);

  const directory = mkdtempSync(join(tmpdir(), 'episteme-console-'));
  try {
    const htmlPath = join(directory, 'report.html');
    const htmlRun = spawnSync(process.execPath, [CLI, '--html', htmlPath], { encoding: 'utf8' });
    assert.equal(htmlRun.status, 0, htmlRun.stderr);
    assert.ok(readFileSync(htmlPath, 'utf8').includes('EPISTEME P77 receipt console'));
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

test('CLI exits non-zero on a tampered receipt and on bad arguments', () => {
  const directory = mkdtempSync(join(tmpdir(), 'episteme-console-bad-'));
  try {
    const analysisDir = join(directory, 'analysis');
    const guard = clone(guardJson()) as Record<string, JsonValue>;
    const duplicate = guard['w67_biosample_duplicate_fixture'] as Record<string, JsonValue>;
    duplicate['duplicates'] = 42;
    const guardPath = join(analysisDir, 'p77_metric_guard_receipt.json');
    const w72Path = join(analysisDir, 'p77_w72_receipt_only_replication_receipt.json');
    // writeFileSync is not recursive: create the temp analysis directory first.
    mkdirSync(analysisDir, { recursive: true });
    writeFileSync(guardPath, JSON.stringify(guard), 'utf8');
    writeFileSync(w72Path, JSON.stringify(w72Json()), 'utf8');
    const badRun = spawnSync(process.execPath, [CLI, '--dir', analysisDir, '--json'], { encoding: 'utf8' });
    assert.equal(badRun.status, 1, badRun.stderr);
    const payload = JSON.parse(badRun.stdout) as { ok: boolean; failed: number };
    assert.equal(payload.ok, false);
    assert.ok(payload.failed > 0);
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
  const lines: string[] = [];
  const code = runCli(['--bogus'], { out: (line) => lines.push(line), err: (line) => lines.push(line) });
  assert.equal(code, 2);
  assert.ok(lines.some((line) => line.includes('unknown argument')));
});
