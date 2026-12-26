# EPISTEME-P77 W71 — Workbook-to-Source Reconciliation and Appendix C Fingerprint Court

**2026-12-27 KST.** Role: Verifier (secondary Editor); scientific semantic authority: [Notion canonical research ledger](https://app.notion.com/p/41eef561cf92813caa0de210e2c49385) (not re-read this session); status: P77 identity REVIEW ACTIVE, S-BIAD602 PAUSED, P78/PAPER HOLD.

## 0. Pre-registration (committed before the W71 run)

**Q1, cell provenance.** Do the numeric cells of the three GEO detail sheets in the author workbook (`geo-gpt4`, `Geo-llama3`, `Geo-medllama`) equal a direct recomputation from the released Zenodo v2/v3 outputs and the released heuristic labels, using positional pairing and the exact lowercase `tissue` match, to within 1e-6? The same comparison is run on the `BioSample - GPT-4` sheet as a positive control, because W69 already recovered the printed BioSample F(2,10)=27.68 from its recall block. The two rounded BioSample model sheets (`BioSample  - Llama3`, `BioSample - Medllama`) store only 2-decimal values and stay outside the exact cell court.

**Q2, Appendix C fingerprint.** Do the printed Appendix C statistics that depend only on the 6×3 recall matrix agree with the workbook matrix under the printed rounding half-unit: the three per-arm means, the sample variances of d1 = LLM+DD − baseline and d2 = LLM+CEDAR − baseline, the equal-variance F ratio (df 5,5) and its two-sided p, the tie-corrected Friedman statistic and p, and the BioSample RM-ANOVA F and p? The GEO RM-ANOVA pair is tested the same way and is expected to fail on the W67 arithmetic ground.

**Q3, correction sensitivity.** If Q1 returns a discrepant cell inside a six-row block, does substituting the released-source value into that single arm-task triple make the GEO six-row RM-ANOVA reproduce the printed F(2,10) = 1.08 and p = 0.439 under display rounding (F ± 0.005, p ± 0.0005)?

**Method.** Inputs are the pinned Zenodo v2/v3 `Data.zip` (SHA-256 `bebd5b8771bd8e572f5efe7fe9c9f0177dcca98e874021b5fefbdd240f81595c`) and the author workbook (SHA-256 `3c95456d42326dba210c0943489988895ffeba2ac09eb3d0e84124e54fcfb935`); both hashes are checked before any read. Each detail sheet block holds three arm rows (baseline, LLM+DD, LLM+CEDAR) and two query blocks (organ, blood; columns B–D and F–H), with cancer blocks at rows 5–7, 18–20 and 26–28. A recomputed cell is precision = TP/(TP+FP), recall = TP/(TP+FN) and F1 = 2PR/(P+R), with a 0 convention when the denominator is 0. The fingerprint reuses the W68 `calculate` (RM-ANOVA F, p, means, tie-corrected Friedman) and adds sample variances of d1 and d2, their ratio, and the two-sided F(5,5) survival from a standard-library incomplete beta continued fraction.

**Falsifiers.** Q1 fails if any GEO cell differs from its recomputed value by more than 1e-6, and the differing cells are recorded one by one. Q2 fails for a statistic whose recomputed value falls outside its printed half-unit interval. Q3 is confirmed only if a corrected GEO metric block lands inside F ± 0.005 and p ± 0.0005 around 1.08 and 0.439.

**Scope limits fixed in advance.** This is a conditional, positional-pairing replay of released aggregates. It does not rerun an author model, does not identify the original run, model/cell identity or 6×3 subject manifest, and changes no gap count unless a register item is actually closed.

## 1. Inputs and hashes

The three held originals were downloaded again from Drive on 2026-12-27 and hashed locally before any read. The Zenodo v2/v3 archive is 3,992,768 B with SHA-256 `bebd5b8771bd8e572f5efe7fe9c9f0177dcca98e874021b5fefbdd240f81595c` (Drive ID `1aEtrveLusvUspkPJF-1t0UYrx5ZWYOBK`), the author workbook is 29,533 B with SHA-256 `3c95456d42326dba210c0943489988895ffeba2ac09eb3d0e84124e54fcfb935` (Drive ID `1iT7YVcGanPuxbjjHgiOlYxONe-KMusDw`), and the publisher-preserved R2 manuscript PDF is 5,437,099 B with SHA-256 `d8e6f1235e3d187824b1d0ce4d761e55e7908c54b73e95c909a4ea392cfa75e0` (Drive ID `1vQg-1h7cL65CpAt2UPi3VZRto7FAFFAE`). The module checks both data hashes and the ZIP CRC before reading; the printed values were transcribed from the R2 PDF, manuscript pp. 11–12 (rendered PDF pages 15–16, duplicated at pp. 30–31). No raw source bytes are committed.

## 2. Executed and not executed

Executed: the new module `analysis/p77_w71_workbook_source_reconciliation.py` on the pinned archive and workbook (receipt `analysis/p77_w71_workbook_source_reconciliation_receipt.json`), the full local unittest suite with and without the pinned source paths, the code-rigor v0.2.0 strict gate on the three new Python files, and the paper-mode slop gate on this report. The rerun recomputes 108 GEO cells, 54 `BioSample - GPT-4` cells, the two 6×3 recall fingerprints, the macro-recall and overall percentages, and the what-if substitution.

Not executed: no author model, notebook or label generator was run; no author email was sent (0 messages); the path-filtered push triggered no GitHub Actions run, and after the push a manual workflow_dispatch of the P77 custody snapshot workflow ran on HEAD `81389da` (run 51973150789, success, 25 s), while none of the four workflows runs the analysis test suite; the Notion ledger and inbox were not modified this session, so the inbox is reported unchecked. The GEO liver label member remains absent from the archive (W68), and the two 2-decimal BioSample sheets (`BioSample  - Llama3`, `BioSample - Medllama`) were not reconciled exactly.

## 3. Results

### 3.1 GEO cell reconciliation (Q1) — REPLAYED, conditional on positional pairing

Across the three GEO detail sheets, the two cohorts whose heuristic labels are released (ovarian, lung) give 36 cells per sheet and 108 cells in total: 3 arms × 2 queries × 3 metrics × 2 cohorts × 3 sheets. Of these, 105 cells match the released-source recomputation within 1e-6 and 35 of 36 arm-task triples are fully exact. `Geo-llama3` and `Geo-medllama` are exact 36/36; `geo-gpt4` is exact 33/36 and fails on one arm-task triple (lung cancer, organ query, baseline arm, cells B26:D26). The unreconciled 54 cells are the three liver blocks of the three sheets, where the released GEO liver label member is absent (W68), and the ovarian and lung labels are the released heuristic files matched row by row by position.

| Cell (geo-gpt4, lung organ, baseline) | Workbook | Recomputed from released GEO bytes | TP / FP / FN |
| --- | ---: | ---: | --- |
| Precision (B26) | 0 | 1.0 | 33 / 0 / 252 |
| Recall (C26) | 0 | 0.11578947 (33/285) | 33 / 0 / 252 |
| F1 (D26) | 0 | 0.20754717 (66/318) | 33 / 0 / 252 |

The 105 exact cells also fix the numeric model identity of the `geo-gpt4` sheet: its ovarian organ LLM+CEDAR cells are 51 TP / 231 retrieved / 117 positives (precision .220779, recall .435897, F1 .293103), which equal the released GPT-4 GEO output and differ from the released Llama3 output (14 TP / 43 retrieved: .325581, .119658, .175). The arm labels inside the sheet read `Llama3+DD` and `Llama3+CEDAR`, so the label line conflicts with the numbers, and the numbers are GPT-4's. The GEO liver rows (3 sheets × 18 cells = 54 cells) stay unchecked because `annotated_800_geo_simple_liver.txt` is absent.

### 3.2 BioSample positive control — REPLAYED

`BioSample - GPT-4` gives 54 cells across the three cancers: 49 match exactly and 5 stay inside a rounding grid of at most 0.00304 absolute difference. The five rounded cells are precision and recall of the ovarian-organ block (for example workbook 0.91 against recomputed 0.9130435); their F1 cells match exactly. The same bytes therefore reproduce the W69 positive control, and the recomputation returns full-precision cells exactly; what remains on this sheet is 2–3-decimal transcription rounding only.

### 3.3 Appendix C numeric fingerprint (Q2)

| Statistic | Printed (R2 pp. 11–12) | BioSample - GPT-4 recall matrix | Match | geo-gpt4 recall matrix | Match |
| --- | --- | ---: | --- | ---: | --- |
| RM-ANOVA F(2,10) | 27.68 / 1.08 | 27.682386 | yes | 2.740247 | **no** |
| RM-ANOVA p | 0.0001 / 0.439 | 8.3807e-05 | yes | 0.112480 | **no** |
| Friedman χ² | 9.48 / 4.59 | 9.478261 | yes | 4.588235 | yes |
| Friedman p | 0.0087 / 0.10 | 0.008746 | yes | 0.100850 | yes |
| Var(d1), d1 = LLM+DD − baseline | 0.013 / 0.113 | 0.013051 | yes | 0.112955 | yes |
| Var(d2), d2 = LLM+CEDAR − baseline | 0.080 / 0.376 | 0.080315 | yes | 0.375572 | yes |
| Var ratio F(5,5) | 6.15 / 3.32 | 6.153744 | yes | 3.324964 | yes |
| Two-sided ratio p | 0.07 / 0.21 | 0.067818 | yes | 0.213326 | yes |
| Macro recall %, baseline / DD / CEDAR | 20/21/82 | 20.399 / 21.097 / 81.746 | all yes | 14.905 / 2.047 / 44.005 | DD **no** (printed 3%), rest yes |
| Across both datasets, recall 18% → 63% | 18 / 63 | 17.652 / 62.876 | yes | | |
| Across both datasets, precision 58% → 66% | 58 / 66 | 58.333 / 65.939 | yes | | |

Every printed Appendix C statistic that depends only on the 6×3 recall matrix agrees with the workbook matrix under its printed half-unit, with two exceptions. The first exception is the GEO RM-ANOVA F and p pair (2.740247 and 0.112480 against printed 1.08 and 0.439), already recorded by W67 as an internal arithmetic mismatch. The second is the printed GEO GPT-4+DD macro recall of 3%, which does not round from the matrix mean 2.047%. The GEO variance ratio 3.324964 sits at the edge of the printed [3.315, 3.325] band and passes; a ratio computed from the two printed rounded variances (0.376/0.113 = 3.327) would print 3.33, so the ratio adds little beyond the two variance values themselves.

### 3.4 Correction sensitivity (Q3) — COMPUTATIONAL, what-if

| geo-gpt4 block | Before F / p | After B26:D26 substitution F / p | Within printed 1.08 ± 0.005 and 0.439 ± 0.0005 |
| --- | --- | --- | --- |
| precision | 0.484322 / 0.629847 | 1.103801 / 0.368849 | no |
| recall | 2.740247 / 0.112480 | 2.855507 / 0.104467 | no |
| F1 | 2.019156 / 0.183411 | 2.156244 / 0.166504 | no |

The precision block moves toward the printed F value (1.1038 against 1.08, delta 0.0238) and still fails both bands: p stays at 0.368849 against 0.439 (delta 0.0702). The recall and F1 blocks move further away. Substituting the released-source values does not recover the printed GEO F and p pair, and no author file was changed by this what-if.

## 4. Negative controls and sensitivity

- Positive control: the same recomputation and block construction recover printed BioSample F(2,10) = 27.68, Friedman 9.48, Var(d1) .013, Var(d2) .080, ratio 6.15 and p .07 from the BioSample - GPT-4 recall matrix. A failed construction would not reproduce these six numbers.
- Specificity: `Geo-llama3` and `Geo-medllama` match 36/36 their own released outputs, and the 33 exact `geo-gpt4` cells separate GPT-4 values from Llama3 values (ovarian LLM+CEDAR recall .435897 against .119658). The single mismatch is therefore a workbook cell value, and not a sheet-to-model mapping artefact.
- Mutation and boundary tests: the 13 unit tests check TP/FP/FN arithmetic, the zero-support 0 convention, the incomplete-beta identities and F(2,10) agreement with the W67 closed form, the [1.075, 1.085] and p boundaries, and that moving one matrix cell changes F. Five contract tests cover the real-source numbers and are skipped without the pinned paths.
- Boundary reading: the GEO variance-ratio p (two-sided, df 5,5) is computed from the incomplete-beta continued fraction and equals 0.213326; the BioSample ratio p equals 0.067818.

## 5. Limitations and gap-ID update

- The replay pairs rows by position, uses the released heuristic labels, and inherits W68's finding that the label rule is an in-sample reconstruction rather than biological gold truth. The GEO liver label member is absent, and the authors' label generator, run IDs and original 6×3 statistical input were not obtained (A08).
- The fingerprint match identifies the numerical matrix behind the sibling statistics. It does not identify the procedure that produced the printed F and p pair, and the following rivals stay open: a transcription error at reporting, a different unpublished input table, another analysis route, or a software difference that we cannot inspect.
- The printed GEO GPT-4+DD macro recall of 3% against the matrix mean 2.047% stays unexplained; it is one percentage point, and it changes no significance conclusion.
- Gap register unchanged: active categories remain **16 = F7/A6/B3** (F01–F07, A02, A03, A04, A08, A10, A12, B04, B05, B06). W71 creates no new gap ID and closes none; this is a verification court. A08 remains the top gate. P77 identity REVIEW ACTIVE; S-BIAD602 PAUSED; P78/PAPER HOLD. Inbox unchecked (not read this session).

## 6. Next decisive test (one)

The W69/W70 next step stands unchanged: the owner's decision to send the A08 author data request (original label generator including the missing GEO liver label; per-query TP/FP/FN and the zero-support convention; original 6×3 inputs with model, run and cell identity). If the authors supply a 6×3 table that reproduces F(2,10) = 1.08, p = 0.439 under a stated procedure, the W67 GEO arithmetic discrepancy claim is qualified accordingly.

## 7. Reproduction and test counts

```bash
git clone --depth 1 https://github.com/WhoSia/EPISTEME.git && cd EPISTEME/analysis
python3 p77_w71_workbook_source_reconciliation.py Data.zip workbook.xlsx
python3 -m unittest discover -s . -p 'test_p77_*.py'          # 173 tests: 161 pass, 12 skip
EPISTEME_W66_ZIP=Data.zip EPISTEME_W69_ZIP=Data.zip EPISTEME_W69_XLSX=workbook.xlsx \
  EPISTEME_W71_ZIP=Data.zip EPISTEME_W71_XLSX=workbook.xlsx \
  python3 -m unittest discover -s . -p 'test_p77_*.py'         # 173/173 pass
```

- Suite at base head `43e70b2` plus W71: 173 tests (155 existing W58–W69 tests, 13 new W71 unit tests, 5 W71 source-contract tests). Without source paths: 161 pass and 12 skip. With the pinned ZIP and XLSX: 173 pass, 0 fail, 0 skip.
- code-rigor v0.2.0 strict on the three new Python files: 0 error, 0 warning. slop_gate v1.0.0 `--mode paper --strict` on this report: 0 error, 0 warning.
- CI: the push path filters leave 0 push-triggered runs on `main`; manual workflow_dispatch run 51973150789 at `81389da` succeeded in 25 s (P77 custody snapshot only, no analysis tests).
- Input SHA-256 prefixes: `bebd5b8771bd` (ZIP), `3c95456d4232` (XLSX), `d8e6f1235e3d` (R2 PDF).

## 8. URA question check (Knowledge inbox RT-20261207-014)

Questions applied as in W69: A02 (what changes if solved), A06 (which gap remains), A07 (what would disconfirm), A12 (rival explanations).

- A02: an A08 answer decides whether the printed F and p pair can be re-derived at all, and whether the 3% macro recall has another summary definition.
- A06: no public method fills A08; the remaining step is an author-side data request, not another workbook sweep.
- A07: if the authors supply a 6×3 input that reproduces F(2,10) = 1.08, p = 0.439 under a stated procedure, the GEO discrepancy claim is withdrawn or qualified.
- A12: rounding, version, an unarchived input pool, a different metric sheet and a transcription error in one workbook cell were tested; the model-sheet rival is excluded by the 36/36 and 33/36 cell matches, and the cell-correction rival fails the display-rounding test.

Role: Verifier (secondary Editor) | Item: W71 — GEO workbook cell reconciliation and Appendix C fingerprint (A08-adjacent verification)
HEAD: 43e70b2 -> W71 commits
Did: 105/108 GEO cells exact from released bytes; one mismatched triple geo-gpt4 B26:D26 = 0/0/0 (recomputed 1.0 / 0.115789 / 0.207547; 33 TP, 0 FP, 252 FN); printed GEO Var(d1) .113, Var(d2) .376, ratio 3.32, p .21, Friedman 4.59 and p .10 all match the geo-gpt4 recall matrix, and printed GEO F(2,10) 1.08 / p .439 do not; substitution gives F 2.856 (recall), 1.104 (precision), 2.156 (F1), none matching
Checks: python3 -m unittest discover -s . -p 'test_p77_*.py' — 173 tests, 161 pass / 12 skip without sources, 173/173 with sources; code-rigor v0.2.0 0E/0W; slop_gate paper strict 0E/0W; inputs SHA-256 bebd5b8771bd (ZIP), 3c95456d4232 (XLSX), d8e6f1235e3d (R2 PDF)
HOLD/UNVERIFIED: author 6×3 statistical inputs, label generator, GEO liver label and run identity (A08); printed GEO DD macro recall 3% vs matrix 2.047%; Notion inbox unchecked
Next decisive test / user action: owner approval to send the W69 A08 author data request
