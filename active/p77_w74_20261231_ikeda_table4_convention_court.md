# EPISTEME-P77 W74 — Ikeda et al. 2025 Table 4 Multi-Term Convention Court (A10 closed)

**2026-12-31 KST.** Role: Verifier. Base `857d268e`. Semantic authority: [Notion P77 ledger](https://app.notion.com/p/41eef561cf92813caa0de210e2c49385) (read only this session; page still titled W69). Status: P77 identity REVIEW ACTIVE; S-BIAD602 PAUSED; P78/PAPER HOLD.

## 0. Pre-registration (before the run)

**Q1.** Does the archived Zenodo v1 MetaSRA output (`result_metasra.tsv`, MD5 `1b06e0478a3014fa99991d7901c16db4`) reproduce the printed Table 4 MetaSRA row (.903 / .721 / .782 / .937) under the definitions in Methods "Evaluation score calculation" and the authors' own evaluator? W51 scored the comma-joined multi-term strings as single CVCL predictions and got .867 / .721 / .795 / .927.
**Q2.** What changes when a multi-term output is treated as unmapped ("not unique", the convention of the authors' `metasraout2evaltable.awk`: several CVCL rows for one accession become `not unique`)?
**Q3.** With the released gold standard (298 cell-line entries, 302 non-cell-line entries, n=600), is there an integer outcome table other than the archived one that prints the Table 4 MetaSRA row? Enumerate every integer solution.
**Falsifiers.** Q1/Q2 fail if any of the four metrics misses its printed three-decimal value under half-up rounding. Scope: published files and the authors' committed evaluator only; no pipeline rerun, no ontology download (A12), no author contact.

## 1. Inputs and hashes

Fresh 2026-12-31 download of Zenodo record [14881142](https://doi.org/10.5281/zenodo.14881142) (published 2025-02-24, CC0); all four W51 MD5 pins match: gold standard 22,233 B `c9edfb4b…` SHA-256 `28b8fe71…`; MetaSRA output 47,781 B `1b06e047…` `cb2807b3…`; LLM-assisted output 577,624 B `90a11f62…` `c397b398…`; testset input 1,812,140 B `ae35e7a9…` `5610f429…`. Published text: Ikeda et al. 2025, *GigaScience* giaf070, PMC12205978 full-text XML (Table 4; Methods "Evaluation score calculation"; Results prose "we considered the output incorrect"). Evaluator: `sh-ikeda/bsllmner` commit `2f2bc0b0bfd38729878e1e6dd47d88bb5ef392e8`, blobs `calc_accuracy.awk 04250f685d45…` (last changed 2024-12-12), `calc_coverage.awk eb62ae77d2d6…` (2024-12-12), `metasraout2evaltable.awk 0161e9948866…` (2024-10-14) — all predate the Zenodo release. Fork HEAD `e0c99283f8a2…` (2025-02-25).

## 2. Executed and not executed

Executed: MD5/SHA-256 rehash; W51 replay rerun (unchanged numbers); new module + 12 tests + receipt; the three authors' AWK scripts run under mawk on column projections (MetaSRA raw, MetaSRA not-unique, LLM `Final output`); Table 4 and Methods read from the Europe PMC XML.
Not executed: MetaSRA pipeline rerun and ontology dump download (A12 stays open); Supplementary Table S1 per-experiment check (docx not retrieved); author contact; no email, no login. Notion P77 ledger was read but not rewritten (last edited 2026-12-25, still W69; W70–W73 are also absent there). Knowledge inbox open list read: no EPISTEME rows.

## 3. Results

### 3.1 Q1/Q2 — the MetaSRA row is reproduced only with multi-term outputs unmapped

Table 4 columns map 1:1 to the evaluator's `accuracy for CVCL` (cell line accuracy), `coverage for CVCL` (cell line coverage), `accuracy for not CVCL` (non-cell-line precision) and `coverage for not CVCL` (non-cell-line recall).

| Output and convention | correct_id | wrong_id | unexpected | correct_blank | missed | accuracy | coverage | precision | recall | Table 4 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| MetaSRA, raw multi-term = CVCL | 215 | 11 | 22 | 280 | 72 | .866935 | .721477 | .795455 | .927152 | 1/4 |
| MetaSRA, multi-term = unmapped | 215 | 4 | 19 | 283 | 79 | .903361 | .721477 | .781768 | .937086 | **4/4** |
| LLM-assisted `Final output` | 277 | 3 | 20 | 282 | 18 | .923333 | .929530 | .940000 | .933775 | **4/4** |

Ten MetaSRA rows (7 wrong cell line, 3 missed non-cell line) carry comma-separated CVCL candidate lists; e.g. `SAMN12723276` has five terms, `SAMN10148309` `CVCL:8916, CVCL:JG80`. Moving exactly those ten rows to unmapped changes wrong+unexpected 33→23, missed 72→79, correct_blank 280→283 — the four printed values (.903 / .721 / .782 / .937) all round from the not-unique column. The authors' AWK run agrees digit for digit: not-unique .903361 / .781768 / .721477 / .937086 vs raw .866935 / .795455 / .721477 / .927152; LLM .923333 / .94 / .92953 / .933775.

### 3.2 Q3 — the printed MetaSRA row has one integer solution

Exhaustive enumeration over n=600 with 298/302 gold totals returns exactly one outcome table printing .903 / .721 / .782 / .937: (correct_id 215, wrong+unexpected 23, correct_blank 283, missed 79). That is the archived count table with the ten multi-term rows reclassified unmapped; no other integer counts or rounding route fits.

### 3.3 What the W51 discrepancy was

W51 scored the comma-joined candidate strings as single CVCL predictions, so 7 gold-ID rows became wrong_id and 3 gold-blank rows unexpected_id. The authors' own evaluation table marks repeated CVCL rows for one accession `not unique`, which their accuracy/coverage scripts count as not mapped to CVCL. The paper prose ("we considered the output incorrect") is loose; numerically Table 4 equals the not-unique treatment of the same Zenodo v1 bytes — not a version drift.

## 4. Negative controls

- LLM-assisted row (selection mode, single `Final output`, no multi-term strings) reproduces 4/4 with no convention change.
- Raw MetaSRA scores match only coverage — the ten rows do not alter gold cell-line coverage, so the change is specific to the wrong/unexpected/blank counts.
- W51 replay rerun on the same bytes returns the W51 numbers exactly (MetaSRA 215/72/11/22/280; LLM 277/18/3/20/282).
- Mutation/boundary tests: a wrong MD5 pin raises `ValueError`; the enumeration returns one table only; unit tests cover all five outcome categories and the four metric formulas.

## 5. Gap-ID update

**A10 closed** at its stated gate (published .903 vs saved .867 discrepancy): exact evaluated input = Zenodo v1 testset (MD5 `ae35e7a9…`) and output (MD5 `1b06e047…`); runnable evaluator = the bsllmner AWK blobs above; no author-side file needed. Active register **16 → 15 = F7/A5/B3** (remaining F01–F07, A02, A03, A04, A08, A12, B04–B06). A08 stays first priority; A12 (ontology dumps, pinned environment) stays open — the fork Dockerfile pins only `python:3.9-bookworm` and `nltk==3.8.1` and ontology URLs are mutable `latest`; W73 B04–B06 stay open. P77 identity REVIEW ACTIVE; S-BIAD602 PAUSED; P78/PAPER HOLD.

## 6. Next decisive test (one)

A08 remains the top gate (owner's decision to send the W69 author data request). W74 adds no new A08 path; A12's cheapest public step would be a dated ontology snapshot, not attempted.

## 7. Reproduction and test counts

```bash
git clone --depth 1 https://github.com/WhoSia/EPISTEME.git && cd EPISTEME/analysis
python3 p77_w74_ikeda_table4_convention_court.py DIR --write ../w74_receipt.json
EPISTEME_W74_DIR=DIR python3 -m unittest test_p77_w74_ikeda_table4_convention_court -v  # 12 tests
python3 -m unittest discover -s . -p 'test_p77_*.py'   # 252 tests
```

- Suite at base `857d268e` + W74: 252 tests = 240 existing + 12 W74. Without the source directory: 238 pass / 14 skip; with `EPISTEME_W74_DIR`: 239 pass / 13 skip; 0 fail.
- New W74 tests: 12 (five-way outcome categories, multi-term raw vs unmapped, four metric formulas vs printed definitions, raw row mismatch, unique integer solution, pin rejection, and five receipt-contract tests incl. an optional source-dir recomputation).
- Input SHA-256 prefixes: gold `28b8fe71db19`, result_metasra `cb2807b3fb46`, llm `c397b3986352`, testset `5610f429a669`.

## 8. URA question check (Knowledge inbox RT-20261207-014)

- A02: closes the "what was the exact evaluated input" question for Table 4 — the released Zenodo v1 output itself, not an unheld run.
- A06: A10 is resolved; the remaining gap is A12 (pipeline-level replay with pinned ontology dumps) plus A08.
- A07: if the authors supply a Table 4 computed with multi-term outputs counted as wrong cell-line predictions (.867), the not-unique reading would be withdrawn.
- A12: multi-term handling explains the 0.903/0.867 difference without any version drift; the 62/206 consequent-term difference (W51) is untouched and stays with A12.

Role: Verifier | Item: W74 — Ikeda et al. 2025 Table 4 multi-term convention court (A10)
HEAD: 857d268e -> W74 commits (main)
Did: Zenodo v1 bytes rehashed (4/4 W51 MD5); under the authors' own AWK evaluator MetaSRA not-unique gives .903361/.721477/.781768/.937086 and LLM Final output .923333/.929530/.940000/.933775 — Table 4 8/8; raw multi-term gives W51's .867/.721/.795/.927; 10 multi-term rows (7 wrong, 3 unexpected) are the whole difference; unique integer solution [215, 23, 283, 79]
Checks: unittest discover test_p77_*.py — 252 tests, 238 pass/14 skip (239/13 with EPISTEME_W74_DIR), 0 fail; 12 new W74 tests pass; inputs MD5 1b06e0478a30/90a11f627063/c9edfb4bea76/ae35e7a975c3
HOLD/UNVERIFIED: no pipeline rerun (A12), Supplementary Table S1 not checked; Notion ledger not rewritten (still W69)
Next decisive test / user action: owner approval to send the W69 A08 author data request
