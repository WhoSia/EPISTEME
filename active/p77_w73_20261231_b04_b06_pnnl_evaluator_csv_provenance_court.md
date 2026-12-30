# EPISTEME-P77 W73 — Scout: B04–B06 PNNL Evaluator CSV Provenance Court (no gap change)

2026-12-31 KST. Role: Scout. Base `793c0dc8`. Status: P77 identity REVIEW ACTIVE; S-BIAD602 PAUSED; P78/PAPER HOLD.

B04–B06 are the three public CSV datasets that Sheridan, Schneider & Klein (PNNL-38797, December 2025) gave their three data scientists. The register asks for the exact source version of each. This round checks what the report itself says and what the public landing pages show today. It downloads no data bytes and closes no gap.

## 1. What the report says

PNNL-38797 §3.0 *Dataset Selection* (held copy, Drive `1it5BE3OFpeGLnetFg1CjQ9LoRtbL4mSe`) lists only three paths: `doi:10.15485/1960313`, `doi:10.25584/2229733` and `data.pnnl.gov/group/nodes/dataset/33553`. It gives no version, no file name, no download date and no evaluation date. So "exact source version" is not stated by the source.

## 2. What the landing pages show (2026-12-31, cloud browser, no login)

| Item | Landing | Version shown | License | Files | Bytes/SHA |
| --- | --- | --- | --- | --- | --- |
| B04 | ESS-DIVE, EXCHANGE Campaign 1 | `ess-dive-120a44f1c8a626c-20250311T003739070`, package v3 (v1 May 2023) | CC BY 4.0 | EML + README/methods PDFs + 5 `*_v3.zip` (CSV inside the zips) | not taken |
| B05 | PNNL DataHub node 33708, Global Soil Virus Atlas | none on page (DataCite: 2023, findable) | CC0 1.0 | one Globus tar + README txt (2023-12 path) | not taken |
| B06 | PNNL DataHub node 33553, Iron oxide synthesis dataset | none; no DOI, no license on page | not stated | one Globus tar | not taken |

The register's note that the B06 path "gave HTTP 400" is not reproduced: the path loaded today. Direct HTTP fetch from the run sandbox was refused for `doi.org`, `api.datacite.org` and `data.pnnl.gov` by the sandbox's network policy, so no archive was downloaded or hashed. Receipt: [evidence/p77_w73_b04_b06_provenance_check_20261231.json](../evidence/p77_w73_b04_b06_provenance_check_20261231.json).

## 3. Ruling

- B04: landing verified; the DOI now resolves to v3 (2025-03-11). The report predates the check but does not say whether evaluators got v3 or an earlier version. **Open.**
- B05: landing verified; license CC0; no version identifier. **Open.**
- B06: path resolves; no DOI, license or version. **Open.**
- Gap register unchanged: **16 = F7/A6/B3**. W73 creates no gap ID and closes none. A08 untouched and remains the top gate.

The blocking condition is the same for all three: the public pages can fix today's bytes, not the bytes the evaluators saw. Only the report authors can say which version was supplied. Contacting them is the owner's decision and was not taken.

## 4. Negative controls

- The report text (Drive text extraction) was read through: no version label, CSV file name or date is attached to the three datasets.
- B04's landing lists no bare CSV; all CSVs sit inside `*_v3.zip`, so even today's file identity needs an unpack step that this round did not run.
- Not claimed: that any of the three datasets is or is not AI-ready; that today's v3 equals the evaluated copy.

## 5. Next decisive test (one)

If the owner wants B04–B06 closed at byte level, the step is a one-line question to the PNNL-38797 authors (which version and download date each evaluator received). Without that, the cheapest partial step is to hash today's B04 v3 zips and B05/B06 tars from a machine whose network allows the hosts, recorded as "current public version, evaluation identity unverified".

Role: Scout | Item: B04, B05, B06
HEAD: 793c0dc8 → W73 commit (local branch)
Did: report §3.0 re-read; three landings checked; B04 v3 + CC BY 4.0, B05 CC0, B06 path resolves with no DOI/license; 0 bytes; gaps unchanged 16 = F7/A6/B3
HOLD/UNVERIFIED: no bytes or SHA-256; evaluated version unknown; Notion inbox unchecked
