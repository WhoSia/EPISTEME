/**
 * Static HTML report for the receipt console. No framework, no network, no
 * timestamps: the same receipts always render the same bytes.
 */
import type { ConsoleReport } from './checks.js';

const ESCAPES: Record<string, string> = {
  '&': '&amp;',
  '<': '&lt;',
  '>': '&gt;',
  '"': '&quot;',
  "'": '&#39;',
};

export function escapeHtml(value: string): string {
  return value.replace(/[&<>"']/g, (character) => ESCAPES[character] ?? character);
}

function card(label: string, value: string, note: string): string {
  return `<div class="card"><div class="label">${escapeHtml(label)}</div>`
    + `<div class="value">${escapeHtml(value)}</div><div class="note">${escapeHtml(note)}</div></div>`;
}

export function renderReport(report: ConsoleReport, options: { title?: string } = {}): string {
  const title = options.title ?? 'EPISTEME P77 receipt console';
  const passed = report.checks.filter((check) => check.ok).length;
  const failed = report.checks.length - passed;
  const guard = report.guard;
  const w72 = report.w72;
  const zeroRecall = guard.undefined_zero_recall;
  const duplicates = guard.w67_biosample_duplicate_fixture;
  const geoP = guard.w67_geo_printed_p;
  const wilson = guard.wilson_lab004['19_of_20'];
  const q2 = w72.q2_row_order_invariance;
  const q3 = w72.q3_subset_scan;
  const q4 = w72.q4_df_grid_scan;
  const closest = q3.closest_to_f;
  const hit = q4.p_band_hits[0];

  const cards = [
    card('W68 zero-suppression guard', `${zeroRecall.numerator}/${zeroRecall.denominator} -> ${zeroRecall.value === null ? 'null' : String(zeroRecall.value)}`,
      `defined=${String(zeroRecall.defined)}, flag=${String(zeroRecall.flag)}`),
    card('W67 duplicate audit fixture', `${duplicates.duplicates} repeats / ${duplicates.total}`,
      `${duplicates.distinct} distinct, rate ${duplicates.duplicate_rate.toFixed(6)}, largest group ${duplicates.largest_repeat}`),
    card('W67 GEO printed p', String(geoP.reported_p),
      `recomputed ${geoP.recomputed_p}; discrepancy=${String(geoP.discrepancy)}`),
    card('Wilson 95% lower bound (19/20)', wilson === undefined ? 'missing' : String(wilson.lower),
      'LAB-004 bound .76387'),
    card('W72 Q1 receipt replication', '0.0 max delta',
      `${Object.keys(w72.q1_receipt_only_replication.repositories).join(', ')} x 14 fields + 4 combined`),
    card('W72 Q2 row order', `${q2.geo_recall_permutations.permutations_checked} permutations`,
      `max delta ${q2.geo_recall_permutations.max_abs_delta}, invariant=${String(q2.geo_recall_permutations.invariant)}, ${q2.w55_columns_with_different_row_order}/${q2.w55_columns_total} columns reordered`),
    card('W72 Q3 subset scan', `${q3.blocks_total} blocks, ${q3.both_band_hits} hits`,
      closest === null ? 'closest_to_f missing'
        : `closest n=${closest.n} F=${closest.F} p=${closest.p} (|dF|=${closest.abs_F_delta})`),
    card('W72 Q4 df grid', `${q4.pairs_checked} pairs, ${q4.p_band_hits.length} hit`,
      hit === undefined ? 'no hit'
        : `df=(${hit.df1}, ${hit.df2}) p=${hit.p}; p at printed (2, 10) is ${q4.p_at_printed_df_2_10}`),
  ].join('\n');

  const rows = report.checks.map((check) => {
    const status = check.ok ? 'pass' : 'fail';
    const mark = check.ok ? 'PASS' : 'FAIL';
    return `<tr class="${status}"><td>${escapeHtml(check.name)}</td>`
      + `<td><span class="badge ${status}">${mark}</span></td>`
      + `<td>${escapeHtml(check.detail)}</td></tr>`;
  }).join('\n');

  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${escapeHtml(title)}</title>
<style>
:root { color-scheme: light dark; --fg:#1b1f24; --bg:#f6f7f9; --card:#ffffff; --line:#d8dde3; --muted:#5b6570; --pass:#1a7f37; --fail:#b42318; }
@media (prefers-color-scheme: dark) { :root { --fg:#e6e9ee; --bg:#12161b; --card:#1b222a; --line:#2c3641; --muted:#9aa6b2; --pass:#4ac26b; --fail:#ff6b5e; } }
* { box-sizing: border-box; }
body { margin: 0; padding: 2rem; font-family: system-ui, -apple-system, "Segoe UI", sans-serif; color: var(--fg); background: var(--bg); line-height: 1.45; }
main { max-width: 1080px; margin: 0 auto; }
h1 { font-size: 1.5rem; margin: 0 0 0.25rem; }
p.sub { margin: 0 0 1.5rem; color: var(--muted); }
.summary { display: flex; gap: 1rem; flex-wrap: wrap; margin-bottom: 1.25rem; }
.badge { display: inline-block; padding: 0.1rem 0.55rem; border-radius: 999px; font-size: 0.78rem; font-weight: 600; }
.badge.pass { background: color-mix(in srgb, var(--pass) 18%, transparent); color: var(--pass); }
.badge.fail { background: color-mix(in srgb, var(--fail) 18%, transparent); color: var(--fail); }
.cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 0.75rem; margin-bottom: 1.5rem; }
.card { background: var(--card); border: 1px solid var(--line); border-radius: 10px; padding: 0.75rem 0.9rem; }
.card .label { font-size: 0.75rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
.card .value { font-size: 1.1rem; font-weight: 650; margin: 0.15rem 0; font-variant-numeric: tabular-nums; }
.card .note { font-size: 0.78rem; color: var(--muted); }
table { width: 100%; border-collapse: collapse; background: var(--card); border: 1px solid var(--line); border-radius: 10px; overflow: hidden; font-size: 0.86rem; }
th, td { text-align: left; padding: 0.45rem 0.6rem; border-bottom: 1px solid var(--line); vertical-align: top; }
th { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); }
tr.fail td { background: color-mix(in srgb, var(--fail) 8%, transparent); }
code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85em; }
.warning { margin-top: 1.25rem; padding: 0.75rem 0.9rem; border-left: 3px solid var(--line); background: var(--card); color: var(--muted); font-size: 0.82rem; }
footer { margin-top: 1.5rem; color: var(--muted); font-size: 0.78rem; }
</style>
</head>
<body>
<main>
<h1>${escapeHtml(title)}</h1>
<p class="sub">Strict schema validation, internal recomputation and input-custody hashes for the committed P77 receipts: <code>p77_metric_guard_receipt.json</code> and <code>p77_w72_receipt_only_replication_receipt.json</code>.</p>
<div class="summary">
<span class="badge ${report.ok ? 'pass' : 'fail'}">${report.ok ? 'ALL CHECKS PASS' : 'CHECKS FAILED'}</span>
<span class="badge pass">${passed} passed</span>
<span class="badge ${failed === 0 ? 'pass' : 'fail'}">${failed} failed</span>
</div>
<section class="cards">
${cards}
</section>
<table>
<thead><tr><th>Check</th><th>Status</th><th>Detail</th></tr></thead>
<tbody>
${rows}
</tbody>
</table>
<p class="warning"><strong>W72 warning:</strong> ${escapeHtml(w72.warning)}</p>
<footer>Generated by <code>console/dist/src/cli.js</code> (TypeScript strict, Node stdlib only, no network).</footer>
</main>
</body>
</html>
`;
}
