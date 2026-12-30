# console — EPISTEME P77 receipt console (TypeScript, strict)

Strictly typed validator, recomputation check and static HTML report for the
committed P77 receipts (`analysis/p77_metric_guard_receipt.json`,
`analysis/p77_w72_receipt_only_replication_receipt.json`). Node >= 20, zero
runtime dependencies; TypeScript is the only devDependency.

```
node console/dist/src/cli.js                       # table of 48 checks, exit 1 on failure
node console/dist/src/cli.js --json                # machine-readable check list
node console/dist/src/cli.js --html report.html    # write the static HTML report
node console/dist/src/cli.js --dir analysis        # choose the receipt directory
```

`dist/` is committed so the CLI runs without `npm install`. Rebuild after
editing `src/` or `test/`:

```
cd console && npm install && npm test              # tsc -p tsconfig.json && node --test dist/test/*.test.js
```

What it enforces:

* **Schema** (`src/schema.ts`): hand-written runtime validators for every
  field of both receipts; wrong type, missing field, unknown guard field or
  non-finite number throws `SchemaError` with the JSON path.
* **Internal recomputation** (`src/checks.ts`): guarded `0/0` ratios stay
  `null` with `undefined_zero_denominator`; duplicate counts add up; the W67
  F tail is re-derived from the exact `F(2, df2)` closed form; the printed p
  rounding intervals are re-checked; Wilson intervals are rebuilt from their
  stored `z`; W72 subset/grid records are re-derived (including the closed
  form inverse at df 2, 10); cross-receipt values agree.
* **Input custody**: the SHA-256 and byte counts recorded in the W72 receipt
  are verified against the W55, W71 and W68 receipt files.
* **Report** (`src/report.ts`): one deterministic HTML file with inline CSS,
  all receipt text escaped.
