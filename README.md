# EPISTEME-P77 — Research Identity Adjudication: Historical Testability, Philosophical Reconstitution & Terminal Review

## 2026-12-25 — P77 W69: Clean-clone rerun, stdlib repair of the W68 zero-support module, GEO metric rival court

[Notion canonical W69 and 18 open evidence categories](https://app.notion.com/p/41eef561cf92813caa0de210e2c49385) · [technical report](active/p77_w69_20261225_clean_clone_rerun_stdlib_repair_and_metric_rival_court.md) · [A08 author request draft (not sent)](active/p77_w69_20261225_a08_author_request_draft.md) · [clean-clone rerun receipt](analysis/p77_w69_clean_clone_rerun_receipt.json). A fresh clone at 8f7fa47 ran 142 tests with one import error (`artifact_tool`, not on PyPI; the three W68 zero-support tests were unreachable). The W68 zero-support module now reads the pinned XLSX with zipfile + ElementTree and computes the RM-ANOVA and tie-corrected Friedman in pure Python; 155 tests give 148 pass / 7 skipped without source paths and 155/155 with the pinned ZIP and XLSX. Re-downloaded original bytes (Data.zip SHA-256 `bebd5b8771bd…f81595c`; workbook 29,533 B, SHA-256 `3c95456d4232…cfb935`) reproduce the W67/W68 numbers (subject grain 2,309/2,400 distinct; label replay 4,000/4,000; zero-support F(2,10)=2.740247, p=.112480; tie-corrected Friedman 4.588235, p=.100850) and the W65/W66/W64 audits. New rival court: the same six-row block construction recovers published BioSample F(2,10)=27.682386, p=8.3807e-05, while no GEO sheet × metric block matches published GEO F≈1.08, p=.439. 18 open categories F7/A6/B5; A08 first priority; P77 identity REVIEW ACTIVE; S-BIAD602 PAUSED; P78/PAPER HOLD.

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
