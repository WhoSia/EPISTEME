# EPISTEME-P77 — Research Identity Adjudication: Historical Testability, Philosophical Reconstitution & Terminal Review

## 2026-11-24 — P77 W68: Historical heuristic-label reconstruction and zero-support GEO sensitivity

[Notion canonical W68 and 18 open evidence categories](https://app.notion.com/p/41eef561cf92813caa0de210e2c49385) · [technical report](active/p77_w68_20261124_heuristic_label_lineage_and_zero_support_court.md) · [verified aggregate receipt](analysis/p77_w68_rule_and_zero_support_receipt.json). Actual pinned Zenodo v2/v3 ZIP and author XLSX bytes were rehashed. [Historical Rules.ipynb](https://github.com/musen-lab/FAIRMetadataCuration/blob/fcc91cc321c649fd96895eb435e978fb57d00acc/Rules.ipynb) motivates alternative rule implementations. Case-insensitive substring interpretation of manuscript Table 2 reproduces BioSample liver 700/800, lung 800/800, ovarian 794/800; GEO lung/ovarian each 800/800. Reconstructed liver uppercase-acronym and ovarian plasma-precedence variants, actual historical lung branch, and manuscript GEO rule reproduce all five available 800-line label files (4,000/4,000 positional matches, not independent biological truth or attested runtime). Expected GEO liver label member absent. Actual released ovarian GEO blood has zero positive labels and zero exact retrievals for all three layers; workbook geo-gpt4!G5:G7 stores zero recall, although 0/0 is undefined. Sheet title and Llama3 row labels disagree, so model/run identity remains unproven. Conditional workbook replay: 6-row RM-ANOVA F(2,10)=2.740247, p=.112480; dropping ovarian blood gives F(2,8)=2.954477, p=.109441; both non-significant. Tie-corrected Friedman chi-square 4.588235, p=.100850 in both cases agrees with reported rounded Friedman, not reported ANOVA. Macro CEDAR recall changes .440047→.528057. [Label replay](analysis/p77_w68_label_rule_replay.py)/[7 tests](analysis/test_p77_w68_label_rule_replay.py), [zero-support statistics](analysis/p77_w68_zero_support_statistics.py)/[3 tests](analysis/test_p77_w68_zero_support_statistics.py); 10 local mirror tests passed and real pinned source audits ran. A08 explicitly requires actual label generator and missing GEO liver label, zero-support convention, TP/FP/FN and 6×3 matrix/run/cell mapping. P77 identity REVIEW ACTIVE; standalone S-BIAD602 causal case PAUSED; P78/PAPER HOLD. Missing 18 F7/A6/B5; no new original admitted.

## Source code and former research stages

The historical GitHub tree was intentionally compacted *after* a byte-verified full-history and source snapshot was uploaded to Google Drive. The historic programs, original workflows, manuscripts, experimental receipts and previous README have **not** been erased. Find the complete custody receipt, full file inventory, immutable head and restoration instructions in [ARCHIVE.md](ARCHIVE.md).

**Canonical pre-compaction head:** `5404b640ce24e4788ac9b7c300b88a676294aa57` (415 tracked files). [Browse the complete original tree at that commit](https://github.com/WhoSia/EPISTEME/tree/5404b640ce24e4788ac9b7c300b88a676294aa57).

**[Download full-history Git bundle + source snapshot (Google Drive)](https://drive.google.com/file/d/1tC16je1yu9JHSP7jajiNXITJAfM5n_k_/view)**

## Governance and source authority

[**GOVERNANCE.md**](GOVERNANCE.md) is binding. `github-actions[bot]` must never be Git author/committer; Actions remain `contents: read` for computation/receipts. Research OS/Notion is semantic authority; Drive is byte custody; GitHub carries current human-authored research and verified history. No current active research claim should be inferred merely from old CI success or draft manuscripts.

**No P78, no paper submissions, no irreversible repository deletion, no fabricated independent empirical validation.**

## Map

[`active/`](active) · [`analysis/`](analysis) · [`evidence/`](evidence) · [`src/`](src) · [`workflow/`](workflow)

## Start here

[AGENTS.md](AGENTS.md) · [ARCHIVE.md](ARCHIVE.md) · [CLAUDE.md](CLAUDE.md) · [GOVERNANCE.md](GOVERNANCE.md) · [RESEARCH_STATUS.md](RESEARCH_STATUS.md) · [STRATEGY_P77_CURRENT.md](STRATEGY_P77_CURRENT.md)

## Earlier README

The full chronology that used to be on this page is unchanged in [README at 21a6484c](https://github.com/WhoSia/EPISTEME/blob/21a6484c08aa790784de91a07f6e512e3c98e5f2/README.md). "Current" labels there describe their own dates.
