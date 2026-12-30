/**
 * CLI entry for the EPISTEME P77 receipt console.
 *
 *   node console/dist/src/cli.js [--dir analysis] [--html report.html] [--json]
 *
 * Reads the committed metric-guard and W72 receipts, validates their strict
 * schema, runs the internal recomputation checks (and the W72 input SHA-256
 * hashes), prints a table, optionally writes the static HTML report, and
 * exits non-zero when any check fails.
 */
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import type { ConsoleReport } from './checks.js';
import { runChecks } from './checks.js';
import { renderReport } from './report.js';
import type { JsonValue } from './schema.js';
import { parseMetricGuardReceipt, parseW72Receipt, SchemaError } from './schema.js';

const DEFAULT_ANALYSIS_DIR = resolve(dirname(fileURLToPath(import.meta.url)), '../../..', 'analysis');
const GUARD_FILE = 'p77_metric_guard_receipt.json';
const W72_FILE = 'p77_w72_receipt_only_replication_receipt.json';

interface CliOptions {
  analysisDir: string;
  htmlPath: string | null;
  json: boolean;
  help: boolean;
}

const USAGE = [
  'usage: node console/dist/src/cli.js [--dir <analysis dir>] [--html <report.html>] [--json]',
  '',
  '  --dir <path>     directory holding the committed P77 receipts (default: analysis/)',
  '  --html <path>    write the static HTML report to <path>',
  '  --json           print the check results as JSON instead of the table',
].join('\n');

function parseArgs(argv: string[]): CliOptions {
  const options: CliOptions = { analysisDir: DEFAULT_ANALYSIS_DIR, htmlPath: null, json: false, help: false };
  for (let index = 0; index < argv.length; index += 1) {
    const argument = argv[index];
    if (argument === '--dir') {
      const value = argv[index + 1];
      if (value === undefined) throw new Error('--dir needs a path');
      options.analysisDir = resolve(value);
      index += 1;
    } else if (argument === '--html') {
      const value = argv[index + 1];
      if (value === undefined) throw new Error('--html needs a path');
      options.htmlPath = resolve(value);
      index += 1;
    } else if (argument === '--json') {
      options.json = true;
    } else if (argument === '--help' || argument === '-h') {
      options.help = true;
    } else {
      throw new Error(`unknown argument: ${argument}`);
    }
  }
  return options;
}

function readJson(path: string): JsonValue {
  return JSON.parse(readFileSync(path, 'utf8')) as JsonValue;
}

export interface CliIo {
  out: (line: string) => void;
  err: (line: string) => void;
}

export function runCli(argv: string[], io: CliIo = { out: (line) => console.log(line), err: (line) => console.error(line) }): number {
  let options: CliOptions;
  try {
    options = parseArgs(argv);
  } catch (error) {
    io.err(error instanceof Error ? error.message : String(error));
    io.err(USAGE);
    return 2;
  }
  if (options.help) {
    io.out(USAGE);
    return 0;
  }
  let report: ConsoleReport;
  try {
    const guard = parseMetricGuardReceipt(readJson(resolve(options.analysisDir, GUARD_FILE)));
    const w72 = parseW72Receipt(readJson(resolve(options.analysisDir, W72_FILE)));
    report = runChecks(guard, w72, { repoRoot: resolve(options.analysisDir, '..') });
  } catch (error) {
    if (error instanceof SchemaError) {
      io.err(`schema error: ${error.message}`);
    } else {
      io.err(`error: ${error instanceof Error ? error.message : String(error)}`);
    }
    return 2;
  }
  if (options.htmlPath !== null) {
    writeFileSync(options.htmlPath, renderReport(report), 'utf8');
  }
  const passed = report.checks.filter((check) => check.ok).length;
  if (options.json) {
    io.out(JSON.stringify({
      ok: report.ok,
      passed,
      failed: report.checks.length - passed,
      checks: report.checks,
    }, null, 2));
  } else {
    for (const check of report.checks) {
      io.out(`${check.ok ? 'PASS' : 'FAIL'}  ${check.name} — ${check.detail}`);
    }
    io.out('');
    io.out(`${passed}/${report.checks.length} checks passed${options.htmlPath === null ? '' : `; report written to ${options.htmlPath}`}`);
  }
  return report.ok ? 0 : 1;
}

const invokedPath = process.argv[1];
if (invokedPath !== undefined && resolve(invokedPath) === fileURLToPath(import.meta.url)) {
  process.exitCode = runCli(process.argv.slice(2));
}
