# EPISTEME-P77 W70 — Scout: B10 and B11 Closed from Canonical 10_PAPERS Holdings

2026-12-25 KST. Role: Scout. [Canonical Notion research ledger](https://app.notion.com/p/41eef561cf92813caa0de210e2c49385). Status: P77 identity REVIEW ACTIVE; S-BIAD602 PAUSED; P78/PAPER HOLD.

The W56/W67/W68 evidence-gap register listed B10 (Courtot et al. 2022 and Davis & Meltzer 2007) and B11 (Fortier et al. 2011, Fortier et al. 2017 and Rolland et al. 2015) as partial because two of the five cited PDFs were listed in the old Drive ledger and their intake had not been rechecked. Both items are in the canonical `10_PAPERS` folder today; this round verifies the bytes and closes both lines. It does not read the papers in depth and does not touch A08.

## 1. Inputs and hashes

Canonical folder: `10_PAPERS — Canonical Literature Commons` (Google Drive). Name search restricted to that folder with `trashed = false`. Rehashed locally on 2026-12-25:

| Item | Work | Bytes | SHA-256 | Pages |
| --- | --- | ---: | --- | ---: |
| B10 | Davis & Meltzer (2007), *Bioinformatics* 23(14):1846–1847, doi:10.1093/bioinformatics/btm254 | 110,403 | `1a87b94170eaa7b46a3b0346f50d0bc1d9b0246b3d3f37646efc8d3c0855744b` | 2 |
| B11 | Rolland et al. (2015), *Am J Epidemiol*, "Toward Rigorous Data Harmonization in Cancer Epidemiology Research: One Approach" | 108,858 | `d501b1425be02b7e2708b858ae8ccad1c424362a4389b829d6af8097c62819bd` | 6 |

Companion holdings checked in the same folder: Courtot et al. (2022), 932,292 B; Fortier et al. (2011), 423,127 B; Fortier et al. (2017), 456,798 B. Drive creation timestamps of the two newly checked PDFs are 2026-12-23 (before this check), so the register text was stale rather than the intake missing.

First-page text (pypdf) confirms identity: Davis & Meltzer show "Vol. 23 no. 14 2007, pages 1846–1847 ... doi:10.1093/bioinformatics/btm254 ... GEOquery: a bridge between the Gene Expression Omnibus (GEO) and BioConductor"; Rolland et al. show "Practice of Epidemiology Toward Rigorous Data Harmonization in Cancer Epidemiology Research: One Approach".

## 2. Executed and not executed

Executed: two bounded Drive name queries inside the canonical folder; download of both PDFs and SHA-256/byte count; pypdf first-page text extraction; re-read of the single Google Doc `00_MISSING_LITERATURE` (38 entries, [001]–[038]) and search for these works (0 hits).

Not executed: full reading, study-note extension, or any methodological assessment of the two papers; no change to any other gap; no author contact.

## 3. Result and labeled status

- B10 — **closed**: both parts held (`SOURCE-VERIFIED`, first page).
- B11 — **closed**: all three parts held (`SOURCE-VERIFIED`, first page).
- Active gap categories: **18 → 16 (F7 / A6 / B3)**; remaining IDs F01–F07, A02, A03, A04, A08, A10, A12, B04, B05, B06.
- Receipt: [evidence/p77_w70_b10_b11_holdings_check_20261225.json](../evidence/p77_w70_b10_b11_holdings_check_20261225.json).

## 4. Negative controls and sensitivity

- Name searches are restricted to `10_PAPERS` and `trashed = false`; the same search for "GEOquery" returns exactly one file and for "Rolland" exactly one file (no duplicate copy in another folder was substituted).
- Both downloaded PDFs begin with `%PDF-` and parse to the expected page counts; their first-page text matches the register titles and DOI.
- `00_MISSING_LITERATURE` contains no matching entry, consistent with the works being held rather than pending acquisition.
- Not claimed: that the papers support any particular EPISTEME claim; that any new original was admitted.

## 5. Limitations and gap update

- The closure is a custody check (presence and identity), not a reading. Whether these non-AI baselines are adequate for a later causal comparison is a separate question deferred to the causal-access gate.
- W69 (same day) reran the clean-clone suites and drafted the A08 request; its finding that "no gap count changes" holds for W69 itself and is superseded here for B10/B11 only.
- A08 remains the top gate; B04–B06 remain the open non-AI data items.

## 6. Next decisive test (one)

The W69 next step stands: the owner's decision to send the A08 draft. This round adds one bounded follow-up inside the register: when the B10/B11 baseline literature is needed, extend the existing Paper Study Library notes for these two works rather than starting new notes.

## 7. Reproduction

    # same bounded Drive query, then local verification
    sha256sum davis_meltzer_2007.pdf rolland_2015.pdf
    python3 -c "from pypdf import PdfReader; print(PdfReader('davis_meltzer_2007.pdf').pages[0].extract_text()[:200])"

Inputs: two PDFs (SHA-256 above). No code or test changes in this round.

Role: Scout | Item: B10, B11
HEAD: a16393dfb1e1 → W70 commits
Did: verified Davis & Meltzer 2007 (110,403 B) and Rolland et al. 2015 (108,858 B) in 10_PAPERS; B10 and B11 closed; active gaps 18 → 16 (F7/A6/B3)
Checks: Drive folder-restricted name search + sha256 + pypdf first page — both match; 00_MISSING_LITERATURE 38 entries, 0 matching
HOLD/UNVERIFIED: no deep reading of either paper; A08 (author 6×3 inputs/label generator) still open
Next decisive test / user action: owner approval to send the W69 A08 draft
