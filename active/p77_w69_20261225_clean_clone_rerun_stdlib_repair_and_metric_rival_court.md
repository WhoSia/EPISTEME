# EPISTEME-P77 W69 — Clean-Clone Regression Rerun, Standard-Library Repair of the W68 Zero-Support Module, and GEO Metric Rival Court

2026-12-25 KST. Role: Verifier (secondary Editor). [Canonical Notion research ledger](https://app.notion.com/p/41eef561cf92813caa0de210e2c49385). P77 identity REVIEW ACTIVE; S-BIAD602 standalone causal case PAUSED; P78/PAPER HOLD. This round re-runs the recorded W64–W68 suites in a fresh clone, repairs one reproducibility defect found in the checked-in W68 module, and adds one bounded rival-metric check. It identifies no author run and changes no gap count.

## 1. Pinned inputs and environment

- Base head: `8f7fa4768640e020a086a87f5d7c751ac7984337`. Fresh `git clone` of `WhoSia/EPISTEME` `main`, Python 3.12.16. After the repair, the checked-in test suite imports only the standard library.
- Held original Zenodo v2/v3 [Data.zip](https://drive.google.com/file/d/1aEtrveLusvUspkPJF-1t0UYrx5ZWYOBK/view), 3,992,768 B, SHA-256 `bebd5b8771bd8e572f5efe7fe9c9f0177dcca98e874021b5fefbdd240f81595c`; re-downloaded from Drive and re-hashed 2026-12-25; ZIP CRC verified.
- [Author workbook](https://drive.google.com/file/d/1iT7YVcGanPuxbjjHgiOlYxONe-KMusDw/view), 29,533 B, SHA-256 `3c95456d42326dba210c0943489988895ffeba2ac09eb3d0e84124e54fcfb935`; re-downloaded and re-hashed 2026-12-25.
- No raw source bytes are committed. Committed aggregate record: [W69 clean-clone rerun receipt](../analysis/p77_w69_clean_clone_rerun_receipt.json).

## 2. What was executed and what was not

Executed in a clean clone at the base head:

- `python3 -m unittest discover -s . -p 'test_p77_*.py'` **before any change**: 142 tests, 138 passed, 1 error, 3 skipped (source paths not supplied); with `EPISTEME_W66_ZIP` supplied, 142 tests, 141 passed, 1 error. The error is an import failure at `analysis/p77_w68_zero_support_statistics.py:10`: `from artifact_tool import Blob, SpreadsheetFile` → `ModuleNotFoundError: No module named 'artifact_tool'`. The three W68 zero-support tests were unreachable. `artifact_tool` is not on PyPI (`pip download artifact_tool`: "No matching distribution found"); installing `scipy` 1.18.1 from PyPI does not help. The W68 report's "10 local mirror tests passed" therefore relied on a package supplied by that mirror environment and never declared in the repository.
- **After the repair**: 155 tests, **148 passed / 7 skipped / 0 error** without source paths, and **155/155 passed** with `EPISTEME_W66_ZIP`, `EPISTEME_W69_ZIP` and `EPISTEME_W69_XLSX` set to the pinned files. The 7 skips are the optional real-source contract tests (W66: 3, W69: 4).
- Real-source audits re-executed on the re-downloaded originals: W67 subject grain, W67 arithmetic court, W67 sphericity court, W68 label rule replay, W68 zero-support statistics, W65 parser sensitivity and rank reversal, W66 parser factorial and shift controls, W66 subcohort grain, W64 GEO title crosscheck, W64 output shape fingerprint, and the new W69 metric rival court.
- The W65 item left open in W65/W66 ("a 20th missing-query test not yet rerun from a clean clone") is now closed: the three W65 test modules (9 + 4 + 7 = 20 tests) pass in the clean clone.

Not executed (HOLD): the authors' production label generator, any model call, the original 6×3 statistical inputs, model/run/cell identity, and the published ANOVA itself. These commits touch no workflow path, so no GitHub Actions run is triggered (the only push-triggered workflow is path-filtered to `.github/workflows/p77_custody_snapshot.yml`).

## 3. Results

### 3.1 Clean-clone rerun of the recorded suites — REPLAYED (local, stdlib)

| Suite (module tests) | Result in clean clone |
| --- | --- |
| W67 arithmetic (5) | BioSample `F=27.68, p=.0001` consistent after display rounding (standard-F p=8.3838e-05); GEO `F≈1.08, p=.439` inconsistent (standard-F p=.3761249, outside the F-rounding interval [.374582,.377676]) |
| W67 sphericity (6) | unreported third variance in [.0285019, .1574981] |
| W67 subject grain (7) | 2,400 released BioSample positions; 2,309 distinct canonical JSON objects; 91 repeated positions; cross-cancer intersections 0 |
| W68 label replay (7) | BioSample liver 700/800 (whole-word 762), lung 800/800, ovarian 794/800; GEO lung 800/800, ovarian 800/800; reconstructed/historical candidates 800/800 on all five available label files (4,000/4,000 positional matches); `Data/annotated_800_geo_simple_liver.txt` absent |
| W68 zero-support (3) | released GEO ovarian blood positives 0; exact blood retrievals 0/0/0 (BioSample / LLM / LLM+CEDAR); workbook `geo-gpt4!G5:G7` = 0; six-row RM-ANOVA `F(2,10)=2.740247, p=.112480`; omitting the zero-support row `F(2,8)=2.954477, p=.109441`; tie-corrected Friedman χ²=4.588235, p=.100850 |
| W65 parser sensitivity, rank reversal, provenance gate (9+4+7) | 56 retrieval cells; 108 rank-metric comparisons; 2 strict reversals (both ovarian GPT-4 LLM+CEDAR blood: recall .246754→.993506 vs model .506494→.668831; F1 .395833→.996743 vs model .647303→.774436); provenance gate shape checks pass |
| W66 parser factorial (12) | alias-only changes 1 cell; normalization-only 34; strict reversals vs original {alias_only 0, normalize_only 2, alias_and_normalize 2}; circular offsets with zero tissue conflicts = 1 per cancer; blood reversal survives 794/800 (recall) and 721/800 (F1) misaligned offsets |
| W66 subcohort grain (3) | liver 593/20, lung 616/64, ovarian 457/154 positive rows on a shared 800-row candidate pool; overlap 0 |
| W64 GEO title / output shape / notebook lineage (5+5+10) | own-cancer titles 800/800 in each released GEO cohort; all six MedLlama LLM/CEDAR blocks have at most one key; GPT-4 ovarian CEDAR 800/800 have ≥2 keys |
| W58/W59/W60/W61/W62/W63 suites (5+9+6+3+11+5+6+10+3) | pass |

Reconciled to the committed W68 receipt: matrix equal; |ΔF| = 0; |Δp| ≤ 2.8e-17; Friedman difference 0.

### 3.2 Repair of the checked-in W68 zero-support module — REPLAYED, numbers unchanged

`analysis/p77_w68_zero_support_statistics.py` now reads the pinned XLSX with `zipfile` + `xml.etree.ElementTree` (sheet `geo-gpt4`, cells A1:H28, shared strings and numeric cells) and computes the RM-ANOVA and the tie-corrected Friedman statistic (mid-ranks; χ²_F / (1 − Σ(t³−t)/(n(k³−k))); df=2 survival = exp(−x/2)) in pure Python. The F(2,d₂) survival is reused from `p77_w67_anova_numeric_court.py`. New tests cover the sheet reader (shared string, numeric, inline string, missing sheet, broken ZIP) and a non-numeric recall-cell rejection (negative control). No number changed.

### 3.3 GEO metric rival court — COMPUTATIONAL (conditional workbook replay)

Using the identical six-row (3 cancers × 2 queries) block construction, the `BioSample - GPT-4` recall block recovers the published BioSample `F(2,10)=27.682386, p=8.3807e-05` — a display-rounding match to the published 27.68 / .0001 (positive control). No GEO block matches the published GEO `F≈1.08, p=.439` under the same display-rounding rule (F±.005, p±.0005):

| Sheet | precision F / p | recall F / p | F1 F / p |
| --- | --- | --- | --- |
| geo-gpt4 | 0.484 / .630 | 2.740 / .112 | 2.019 / .183 |
| Geo-llama3 | 0.351 / .712 | 3.185 / .0851 | 3.203 / .0842 |
| Geo-medllama | 3.462 / .0720 | 1.714 / .229 | 2.245 / .157 |

The F value implied by p=.439 at df (2,10) is 0.894909. No single workbook GEO block (three sheets × three metrics) reproduces the published GEO F/p pair. [Rival court code](../analysis/p77_w69_geo_metric_rival_court.py), [3 tests](../analysis/test_p77_w69_geo_metric_rival_court.py).

## 4. Negative controls and sensitivity

- SHA-256 gates: every script rejects an input whose hash differs from the pinned value; the W68 audit additionally rejects a non-numeric recall cell, a broken ZIP and a missing sheet (unit tests).
- Mutation tests: the rival-court predicate rejects F/p pairs outside display rounding, including an F-only match (1.08, .3761249) and the workbook values (2.740247, .112480).
- Positive control: the same six-row construction recovers the published BioSample F/p from the BioSample - GPT-4 recall sheet, so the construction itself is not the failure point for the GEO mismatch.
- Sensitivity: omitting the zero-support ovarian blood row changes df to [2,8] and F to 2.954477 (p=.109441) while the tie-corrected Friedman statistic stays 4.588235. Omitting the row is a sensitivity analysis, not a correction of the paper.

## 5. Limitations and gap-ID update

- Gap register unchanged: **18 open categories = F7 / A6 / B5**. A08 remains first priority: original label generator, missing GEO liver label, per-query TP/FP/FN and zero-support convention, and the original 6×3 statistical inputs with model/run/cell identity.
- The workbook `geo-gpt4` sheet title (GPT-4) and row labels (Llama3 variants) disagree; model/run identity remains unproven.
- The metric rival court rules out only the workbook's own GEO blocks under this six-row construction; it does not identify what the authors actually computed and cannot rule out tables absent from the workbook.
- W68's "10 local mirror tests passed" stays as a mirror-environment statement; the checked-in suite is now verified in a clean clone (148 pass / 7 skipped, 155/155 with source paths).
- No new original admitted. P77 identity REVIEW ACTIVE; S-BIAD602 standalone causal case PAUSED; P78/PAPER HOLD.

## 6. Next decisive test (one)

Send the A08 author data request ([draft](p77_w69_20261225_a08_author_request_draft.md); the send is the human owner's act). If the authors supply the label generator, the per-query TP/FP/FN with the zero-support convention, and the original 6×3 inputs, rerun the ANOVA/Friedman/Holm and covariance-aware sphericity calculations; if nothing arrives within the proposed two-week window, freeze a reproducibility note at "not reproducible from public data" and move it to the Red-team checklist.

## 7. Reproduce commands and test counts

```bash
git clone --depth 1 https://github.com/WhoSia/EPISTEME.git && cd EPISTEME/analysis
python3 -m unittest discover -s . -p 'test_p77_*.py'          # 155 tests: 148 pass, 7 skip (no source paths)
EPISTEME_W66_ZIP=Data.zip EPISTEME_W69_ZIP=Data.zip EPISTEME_W69_XLSX=workbook.xlsx \
  python3 -m unittest discover -s . -p 'test_p77_*.py'         # 155/155 pass
python3 p77_w67_subject_grain_court.py Data.zip
python3 p77_w68_label_rule_replay.py Data.zip
python3 p77_w68_zero_support_statistics.py Data.zip workbook.xlsx
python3 p77_w69_geo_metric_rival_court.py workbook.xlsx
```

- At base head (before repair): 142 tests, 141 pass, 1 error (import), 3 skipped without source paths.
- After repair: 155 tests, 148 pass, 7 skipped without source paths; 155/155 with source paths.
- Input SHA-256 prefixes: `bebd5b8771bd` (ZIP), `3c95456d4232` (XLSX).

## 8. URA question check (Knowledge inbox RT-20261207-014)

Existing plan recorded first: W69 = clean-clone rerun + A08 request draft (RESTART_GIGASCIENCE_AUDIT §4/§6). Questions applied: A02 (what changes if solved), A06 (which gap remains), A07 (what would disconfirm), A12 (rival explanations).

- A02: the A08 answer decides whether the published GEO F/p and the six-subcohort statistic can be re-derived at all; the audit's ceiling ("not reproducible from public data") depends on it.
- A06: no existing public method fills A08; the remaining step is an author-side data request, not another literature sweep.
- A07: the falsifier is fixed — if the authors supply a 6×3 input that reproduces F(2,10)=1.08, p=.439 under a stated procedure, the GEO discrepancy claim is withdrawn/qualified; the metric rival court removes the workbook-internal alternative.
- A12: rounding/version differences, an unarchived sample pool, a different statistical unit, or a different metric/sheet were tested; the last is now excluded for the workbook's own GEO blocks.

Extra cost: one clean clone, one stdlib repair, one small rival court (three GEO sheets × three metrics); no new sources. Duplicates/false positives: none of the recorded numbers moved. Direct progress: one reproducibility defect found and fixed; one rival explanation excluded; no new original admitted. No separate Court or promotion created.
