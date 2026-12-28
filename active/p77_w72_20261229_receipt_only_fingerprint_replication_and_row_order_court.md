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
