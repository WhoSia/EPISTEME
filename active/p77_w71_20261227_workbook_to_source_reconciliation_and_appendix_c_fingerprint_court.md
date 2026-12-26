# EPISTEME-P77 W71 — Workbook-to-Source Reconciliation and Appendix C Fingerprint Court

**2026-12-27 KST.** Role: Verifier (secondary Editor); scientific semantic authority: [Notion canonical research ledger](https://app.notion.com/p/41eef561cf92813caa0de210e2c49385) (not re-read this session); status: P77 identity REVIEW ACTIVE, S-BIAD602 PAUSED, P78/PAPER HOLD.

## 0. Pre-registration (committed before the W71 run)

**Q1, cell provenance.** Do the numeric cells of the three GEO detail sheets in the author workbook (`geo-gpt4`, `Geo-llama3`, `Geo-medllama`) equal a direct recomputation from the released Zenodo v2/v3 outputs and the released heuristic labels, using positional pairing and the exact lowercase `tissue` match, to within 1e-6? The same comparison is run on the `BioSample - GPT-4` sheet as a positive control, because W69 already recovered the printed BioSample F(2,10)=27.68 from its recall block. The two rounded BioSample model sheets (`BioSample  - Llama3`, `BioSample - Medllama`) store only 2-decimal values and stay outside the exact cell court.

**Q2, Appendix C fingerprint.** Do the printed Appendix C statistics that depend only on the 6×3 recall matrix agree with the workbook matrix under the printed rounding half-unit: the three per-arm means, the sample variances of d1 = LLM+DD − baseline and d2 = LLM+CEDAR − baseline, the equal-variance F ratio (df 5,5) and its two-sided p, the tie-corrected Friedman statistic and p, and the BioSample RM-ANOVA F and p? The GEO RM-ANOVA pair is tested the same way and is expected to fail on the W67 arithmetic ground.

**Q3, correction sensitivity.** If Q1 returns a discrepant cell inside a six-row block, does substituting the released-source value into that single arm-task triple make the GEO six-row RM-ANOVA reproduce the printed F(2,10) = 1.08 and p = 0.439 under display rounding (F ± 0.005, p ± 0.0005)?

**Method.** Inputs are the pinned Zenodo v2/v3 `Data.zip` (SHA-256 `bebd5b8771bd8e572f5efe7fe9c9f0177dcca98e874021b5fefbdd240f81595c`) and the author workbook (SHA-256 `3c95456d42326dba210c0943489988895ffeba2ac09eb3d0e84124e54fcfb935`); both hashes are checked before any read. Each detail sheet block holds three arm rows (baseline, LLM+DD, LLM+CEDAR) and two query blocks (organ, blood; columns B–D and F–H), with cancer blocks at rows 5–7, 18–20 and 26–28. A recomputed cell is precision = TP/(TP+FP), recall = TP/(TP+FN) and F1 = 2PR/(P+R), with a 0 convention when the denominator is 0. The fingerprint reuses the W68 `calculate` (RM-ANOVA F, p, means, tie-corrected Friedman) and adds sample variances of d1 and d2, their ratio, and the two-sided F(5,5) survival from a standard-library incomplete beta continued fraction.

**Falsifiers.** Q1 fails if any GEO cell differs from its recomputed value by more than 1e-6, and the differing cells are recorded one by one. Q2 fails for a statistic whose recomputed value falls outside its printed half-unit interval. Q3 is confirmed only if a corrected GEO metric block lands inside F ± 0.005 and p ± 0.0005 around 1.08 and 0.439.

**Scope limits fixed in advance.** This is a conditional, positional-pairing replay of released aggregates. It does not rerun an author model, does not identify the original run, model/cell identity or 6×3 subject manifest, and changes no gap count unless a register item is actually closed.
