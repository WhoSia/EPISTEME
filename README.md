# EPISTEME-P77 — Research Identity Adjudication: Historical Testability, Philosophical Reconstitution & Terminal Review

## 2027-01-01 — metric guard hardening (Q455; research state unchanged)

`analysis/p77_metric_guards.py` now rejects non-boolean `defined` flags, boolean or non-numeric scores, and unnormalized JSON string records (regression tests `analysis/test_p77_w455_metric_guard_edges.py`, 12 tests; `analysis/test_p77_metric_guards.py`, 25 tests). The research state is unchanged from W75 below: 15 active gaps = F7/A5/B3; A08 first priority; P77 identity REVIEW ACTIVE; S-BIAD602 PAUSED; P78/PAPER HOLD.

## 2026-12-31 — P77 W75: A12 ontology snapshot pin court and A02 GenCDE re-check (15 active gaps, no change)

[Notion canonical ledger and 15 open evidence categories](https://app.notion.com/p/41eef561cf92813caa0de210e2c49385) · [W75 report](active/p77_w75_20261231_a12_ontology_pin_and_a02_gencde_court.md) · [W75 receipt](analysis/p77_w75_a12_a02_receipt.json) · [W74 report](active/p77_w74_20261231_ikeda_table4_convention_court.md) · [W74 receipt](analysis/p77_w74_ikeda_table4_receipt.json) · [W73 report](active/p77_w73_20261231_b04_b06_pnnl_evaluator_csv_provenance_court.md) · [W72 report](active/p77_w72_20261229_receipt_only_fingerprint_replication_and_row_order_court.md) · [W71 report](active/p77_w71_20261227_workbook_to_source_reconciliation_and_appendix_c_fingerprint_court.md) · [W70 report](active/p77_w70_20261225_scout_b10_b11_gap_closures.md) · [A08 author request draft (not sent)](active/p77_w69_20261225_a08_author_request_draft.md). W75 (Scout, public HTTP/API metadata only): every MetaSRA ontology source has a dated pre-cutoff (≤ 2025-02-24) archive — Uberon v2025-01-15, DOID v2025-02-03, EFO v3.75.0, Cellosaurus release 51 (Zenodo 14527217, md5 e6328a19…), CL v2025-02-13, ChEBI rel244, UO 2023-05-23 (unchanged to 2026-01-09), ORDO 4.6 zip — plus the 2024 SPECIALIST Lexicon; code is pinned by fork commit e0c99283 and the two Software Heritage snapshots cited by Ikeda 2025. The authors' ontology download date is unpublished, UBERON ext.obo (berkeleybop) is 403 and the ORDO 4.4 URL 404, and three pip packages are unpinned: **A12 stays OPEN — NARROWED** (not IRRECOVERABLE). `datatecnica/GenCDE` is still 404 with no Zenodo/HuggingFace/DataCite/Wayback copy; the successor datatecnica/RoP_biomedical (2026-05-13) is a different vocabulary pipeline, so **A02 stays OPEN — author-only**. Gap register unchanged: **15 = F7/A5/B3** (F01–F07, A02, A03, A04, A08, A12, B04–B06). A08 first priority; P77 identity REVIEW ACTIVE; S-BIAD602 PAUSED; P78/PAPER HOLD.

## Source code and former research stages

The historical GitHub tree was intentionally compacted *after* a byte-verified full-history and source snapshot was uploaded to Google Drive. The historic programs, original workflows, manuscripts, experimental receipts and previous README have **not** been erased. Find the complete custody receipt, full file inventory, immutable head and restoration instructions in [ARCHIVE.md](ARCHIVE.md).

**Canonical pre-compaction head:** `5404b640ce24e4788ac9b7c300b88a676294aa57` (415 tracked files). [Browse the complete original tree at that commit](https://github.com/WhoSia/EPISTEME/tree/5404b640ce24e4788ac9b7c300b88a676294aa57).

**[Download full-history Git bundle + source snapshot (Google Drive)](https://drive.google.com/file/d/1tC16je1yu9JHSP7jajiNXITJAfM5n_k_/view)**

## Governance and source authority

[**GOVERNANCE.md**](GOVERNANCE.md) is binding. `github-actions[bot]` must never be Git author/committer; Actions remain `contents: read` for computation/receipts. Research OS/Notion is semantic authority; Drive is byte custody; GitHub carries current human-authored research and verified history. No current active research claim should be inferred merely from old CI success or draft manuscripts.

**No P78, no paper submissions, no irreversible repository deletion, no fabricated independent empirical validation.**

## Map

[`active/`](active) · [`analysis/`](analysis) · [`evidence/`](evidence) · [`src/`](src) · [`workflow/`](workflow) · [`crates/`](crates) · [`console/`](console)

## Start here

[AGENTS.md](AGENTS.md) · [ARCHIVE.md](ARCHIVE.md) · [CLAUDE.md](CLAUDE.md) · [GOVERNANCE.md](GOVERNANCE.md) · [RESEARCH_STATUS.md](RESEARCH_STATUS.md) · [STRATEGY_P77_CURRENT.md](STRATEGY_P77_CURRENT.md)

## Earlier README

The full chronology that used to be on this page is unchanged in [README at 21a6484c](https://github.com/WhoSia/EPISTEME/blob/21a6484c08aa790784de91a07f6e512e3c98e5f2/README.md). "Current" labels there describe their own dates.
