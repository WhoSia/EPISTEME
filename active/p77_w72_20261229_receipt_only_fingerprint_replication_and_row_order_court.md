# EPISTEME-P77 W72 — Receipt-Only Appendix C Fingerprint Replication and Row-Order Invariance Court

**2026-12-29 KST.** Role: Verifier; scientific semantic authority: [Notion canonical research ledger](https://app.notion.com/p/41eef561cf92813caa0de210e2c49385) (not re-read this session); status: P77 identity REVIEW ACTIVE, S-BIAD602 PAUSED, P78/PAPER HOLD.

## 0. Pre-registration (committed before the W72 run)

**Q1, receipt-only replication.** Can every numeric field of the W71 receipt's `appendix_c_fingerprint` (both repositories: three arm means, RM-ANOVA F and p, tie-corrected Friedman χ² and p, Var(d1), Var(d2), variance ratio, two-sided ratio p, macro recall percentages) and `macro_overall_checks` (combined recall and precision percentages) be recomputed from the committed `analysis/p77_w55_workbook_alignment_receipt.json` matrices alone — without the external Zenodo ZIP or author workbook — to within 1e-12 absolute? The W55 receipt stores the detail-sheet ("source") and "overall tissue" ("overview") 6×3 recall, precision and F1 block matrices of the same author workbook.

**Q2, row-order invariance.** W55 recorded that 12 of 18 metric-method columns differ in row order between the detail sheet and the overview sheet. Does the fingerprint of each of the six repository × metric matrices stay equal within 1e-12 between the source and overview orderings, and is the GEO recall fingerprint invariant across all 720 row permutations of its six rows?

**Q3, exhaustive subset scan.** W68/W69/W71 tested the six-row block and the single zero-support row omission. Does any row subset of size 2–6 of any of the 12 committed 6×3 matrices (2 repositories × 3 metrics × 2 orderings; 57 subsets each = 684 blocks) produce an RM-ANOVA F inside the printed GEO band 1.08 ± 0.005, a p inside 0.439 ± 0.0005, or both? This is a bounded multiplicity scan over the committed matrices only.

**Q4, integer-df grid scan.** With the statistic 1.08 fixed, does any integer F distribution with df1 in 1..10 and df2 in 1..60 (600 pairs) give an upper-tail p in [0.4385, 0.4395]? The printed pair (2, 10, F 1.08, p .439) is already recorded as an internal mismatch (W67).

**Method.** Pure standard library. Matrices are built from the W55 receipt fields `source_values` / `overview_values` (columns = method 0, 1, 2; six rows = query positions). The fingerprint is the W71 `fingerprint` (W68 `calculate`: tie-corrected Friedman and RM-ANOVA F, p from the W67 F(2,·) survival; plus sample variances of d1 = LLM+DD − baseline and d2 = LLM+CEDAR − baseline, their ratio and the two-sided F(5,5) survival from W71's incomplete-beta continued fraction). Row permutation is applied only for Q2; subset blocks use `calculate` directly (df = 2, 2(n−1)).

**Falsifiers.** Q1 fails if any compared field differs by more than 1e-12. Q2 fails if any source-vs-overview or permuted fingerprint differs by more than 1e-12. Q3 returns a hit for every block inside either band, recorded with its ordering, repository, metric and row indices. Q4 returns every df pair inside the p band; the scan is a bounded grid, not a proof over all positive real df.

**Scope limits fixed in advance.** No external source file is read; the W55, W71 and W68 receipts are the only inputs. This court does not recompute any workbook cell from raw bytes, does not identify the authors' 6×3 table or procedure, closes no gap ID and changes no gap count (16 = F7/A6/B3).

## 1. Inputs and hashes

Three committed receipts, read from the working tree and hashed before use; no Zenodo ZIP, author XLSX or PDF byte was opened this session.

| Input | Bytes | SHA-256 | Role |
| --- | ---: | --- | --- |
| `analysis/p77_w55_workbook_alignment_receipt.json` | 10,512 | `3ce1afb66192…92da9609` | the committed 6×3 recall/precision/F1 matrices of BioSample and GEO in source and overview row order (from author workbook MD5 `66fa6ffbf5470a73c9737f3d94470bbc`, Zenodo v3 workbook) |
| `analysis/p77_w71_workbook_source_reconciliation_receipt.json` | 11,332 | `cd401780a4be…2c20d844c` | the W71 fingerprint replicated here |
| `analysis/p77_w68_rule_and_zero_support_receipt.json` | 3,077 | `a5e3b07e588e…afbb1bad4` | the second committed copy of the GEO recall matrix (`zero_support.matrix`) |

## 2. Executed and not executed

Executed: the new module `analysis/p77_w72_receipt_only_fingerprint_replication.py` on the committed receipts (receipt `analysis/p77_w72_receipt_only_replication_receipt.json`) and the full local unittest suite. The rerun rebuilds 12 matrices from the W55 receipt, compares 14 fingerprint fields per repository and 4 combined-macro fields with the W71 receipt, tests source-vs-overview ordering across 6 repository × metric matrices, permutes the GEO recall matrix in all 720 row orders, evaluates 684 row-subset RM-ANOVA blocks, and evaluates 600 integer df pairs.

Not executed: no raw workbook byte was re-read and no ZIP/XLSX hash was recomputed (the files are not in this environment); no author model, notebook or label generator was run; no source was acquired; the Notion ledger and inbox were not touched, so the inbox is reported unchecked; the code-rigor and slop-gate tools named in W71 are not present in this environment and were not run.

## 3. Results

### 3.1 Q1 — receipt-only replication: PASS (exact)

| Repository | Fields compared | Max abs delta | Mismatches |
| --- | ---: | ---: | ---: |
| BioSample - GPT-4 | 14 | 0.0 | 0 |
| geo-gpt4 | 14 | 0.0 | 0 |
| Combined macro (recall 18→63, precision 58→66) | 4 | 0.0 | 0 |

Every numeric field of the W71 receipt fingerprint (three arm means, F, p, Friedman χ² and p, Var(d1), Var(d2), variance ratio, two-sided ratio p, three macro recall percentages) and the four combined percentages is reproduced from the committed W55 matrices with zero absolute difference: BioSample F 27.682386, p 8.3807e-05, Friedman 9.478261, Var(d1) .013051, Var(d2) .080315, ratio 6.153744, two-sided p .067818, macro recall 20.399/21.097/81.746%; GEO F 2.740247, p .112480, Friedman 4.588235, Var(d1) .112955, Var(d2) .375572, ratio 3.324964, two-sided p .213326, macro recall 14.905/2.047/44.005%; combined recall 17.652/62.876%, precision 58.333/65.939%. The W68 committed GEO recall matrix is the same six rows as the W55 source matrix under the row permutation `[0, 3, 1, 4, 2, 5]` (6/6 distinct matches), so two independently committed copies agree and the W71 fingerprint is confirmed without any external file.

### 3.2 Q2 — row-order invariance: PASS (exact, 0.0)

W55 records 12 of 18 metric-method columns whose row order differs between the detail sheet and the overview sheet (all precision and F1 columns; the six recall columns are identical). Despite those 12 disagreements, the fingerprint of every one of the six repository × metric matrices has source-vs-overview max abs delta 0.0, and all 720 row permutations of the GEO recall matrix leave all eight fingerprint fields unchanged (max abs delta 0.0). The RM-ANOVA F and the tie-corrected Friedman statistic depend only on column means, arm ranks and the pooled residual sum of squares, so they are symmetric in the six subject rows by construction; the invariance is now measured, not assumed, and W71's positional row pairing carries no ordering risk.

### 3.3 Q3 — exhaustive row-subset scan: 0 hits (negative result)

| Scan | Count |
| --- | ---: |
| Matrices scanned (2 repositories × 3 metrics × 2 orderings) | 12 |
| Blocks evaluated (row subsets of size 2–6; 57 per matrix) | 684 |
| Non-estimable blocks | 0 |
| F-band hits (1.075–1.085) | 0 |
| p-band hits (.4385–.4395) | 0 |
| Both-band hits | 0 |

No row subset of any committed matrix returns the printed GEO RM-ANOVA pair. The closest block to the F band is an overview-ordered `geo-gpt4` precision block of rows (0, 5) with n = 2: F 1.071214, p .482809, |ΔF| .008786 — outside the F band and far from the printed p. W68's single-row omission (F(2,8) 2.954477, p .109441) is one of these 684 blocks and remains the only previously reported subset result; nothing in the committed matrices moves the GEO recall block toward 1.08.

### 3.4 Q4 — integer-df grid scan at statistic 1.08: one coincidental hit

Of 600 integer df pairs (df1 1..10, df2 1..60), exactly one lands inside p [.4385, .4395]: (df1 10, df2 13) with p .439223. It is not the printed (2, 10). At the printed df (2, 10), F = 1.08 gives p .376125 (W67 closed form), and p .439 would require F .894909. The printed triple therefore stays internally inconsistent under every integer df pair checked except the unrelated (10, 13), which identifies no mechanism.

## 4. Negative controls and sensitivity

- Mutation tests: adding 1e-9 to the stored `geo-gpt4` F in a copy of the W71 receipt flags exactly that field and nothing else; a 1e-6 change to one combined percentage is flagged; raising one overview matrix cell by 0.05 lifts the source-vs-overview delta above 1e-6; changing one GEO recall cell moves F by more than 1e-3.
- Boundary tests: a flat 6×3 matrix gives 0 estimable blocks and 57 non-estimable blocks; a 2×3 block is estimable with df [2, 2]; invalid df (0 or negative) and a single-row matrix raise `ValueError`.
- Specificity: the 12 column row-order disagreements produce zero fingerprint delta; the closest subset block is 0.0088 away from the F band and none of the 684 blocks is in either band.

## 5. Limitations and gap-ID update

- Committed-receipt replay only: the W55 receipt stores the matrices (its `source_md5` is the Zenodo v3 workbook MD5 `66fa6ffb…`, while W71 pinned workbook SHA-256 `3c95456d…`); the two committed copies agree as numbers, but byte identity between those files is not re-verified here because neither file is present.
- The subset (684 blocks) and df (600 pairs) scans are bounded grids, not proofs over all aggregation definitions or all positive real degrees of freedom; a copy of the W55 receipt could not be regenerated from the workbook in this session.
- Gap register unchanged: active categories remain **16 = F7/A6/B3** (F01–F07, A02, A03, A04, A08, A10, A12, B04, B05, B06). W72 creates no gap ID and closes none. A08 remains the top gate. P77 identity REVIEW ACTIVE; S-BIAD602 PAUSED; P78/PAPER HOLD. Inbox unchecked (not read this session).

## 6. Next decisive test (one)

The W69/W70/W71 next step stands unchanged: the owner's decision to send the A08 author data request (original label generator including the missing GEO liver label; per-query TP/FP/FN and the zero-support convention; original 6×3 inputs with model, run and cell identity). W72 adds that no row subset of the committed workbook matrices and no integer df pair reproduces the printed GEO F/p pair, so the workbook-only route has no remaining target in the committed data.

## 7. Reproduction and test counts

```bash
git clone --depth 1 https://github.com/WhoSia/EPISTEME.git && cd EPISTEME/analysis
python3 p77_w72_receipt_only_fingerprint_replication.py          # receipt body (read-only)
python3 -m unittest test_p77_w72_receipt_only_fingerprint_replication -v   # 19 tests
python3 -m unittest discover -s . -p 'test_p77_*.py'          # 192 tests: 180 pass, 12 skip
```

- Suite at base head `e1174058` plus W72: 192 tests = 173 existing W58–W71 tests (161 pass, 12 skip) + 19 new W72 tests (all 19 pass). Without the pinned source paths: 180 pass, 12 skip, 0 fail. With pinned source paths: not run (the external ZIP/XLSX are absent in this environment).
- New W72 tests: 19 (matrix build and rejection, stored-field mutation flags, W68-vs-W55 row permutation, row-permutation invariance, cell-mutation sensitivity, ordering-delta sensitivity, 57-subset count, degenerate matrix, 2×3 estimability, printed pair and inverse F, grid band membership, invalid df rejection, and five committed-receipt contract tests).
- code-rigor and slop_gate: not available in this environment, not run.
- Input SHA-256 prefixes: `3ce1afb66192` (W55 receipt), `cd401780a4be` (W71 receipt), `a5e3b07e588e` (W68 receipt).

## 8. URA question check (Knowledge inbox RT-20261207-014)

Questions applied as in W69/W71: A02 (what changes if solved), A06 (which gap remains), A07 (what would disconfirm), A12 (rival explanations).

- A02: a receipt-only replication decides whether W71's fingerprint depends on unheld external bytes; it does not — zero delta from committed receipts.
- A06: no public method fills A08; the remaining step is an author-side data request, not another workbook sweep.
- A07: if the authors supply a 6×3 input that reproduces F(2,10) = 1.08, p = 0.439 under a stated procedure, the GEO discrepancy claim is withdrawn or qualified.
- A12: rounding (W67), single-cell substitution (W71), row ordering (12/18 columns differ but 0.0 delta), all 684 row subsets and 600 integer df pairs were tested; none recovers the printed GEO pair.

Role: Verifier | Item: W72 — receipt-only replication and row-order invariance of the Appendix C fingerprint
HEAD: e1174058 -> W72 commits (4)
Did: W71 fingerprint reproduced from committed W55 matrices with 0.0 delta (14 fields per repository + 4 combined); source-vs-overview and 720 row permutations leave the fingerprint equal (0.0, 12/18 columns differ in row order); 684 row-subset blocks and 600 integer df pairs give 0 hits in the printed GEO F 1.08 ± .005 / p .439 ± .0005 bands (closest subset F 1.071214, p .482809; only integer df hit (10,13) p .439223)
Checks: python3 -m unittest discover -s . -p 'test_p77_*.py' — 192 tests, 180 pass / 12 skip; 19 new W72 tests pass; input SHA-256 3ce1afb66192 (W55), cd401780a4be (W71), a5e3b07e588e (W68)
HOLD/UNVERIFIED: raw workbook byte not re-read; subset/df scans bounded; printed GEO F/p pair still unexplained; A08 open; Notion inbox unchecked
Next decisive test / user action: owner approval to send the W69 A08 author data request
