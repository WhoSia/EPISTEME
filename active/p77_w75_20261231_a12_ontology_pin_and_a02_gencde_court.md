# EPISTEME-P77 W75 — A12 MetaSRA Ontology Snapshot Pin Court and A02 GenCDE Re-check (no gap change)

**2026-12-31 KST.** Role: Scout. Base `3783979`. Semantic authority: Notion P77 ledger (read; W75 entry appended non-destructively and read back). Status: P77 identity REVIEW ACTIVE; S-BIAD602 PAUSED; P78/PAPER HOLD.

W74 left 15 open categories (F7/A5/B3) and named two public steps: whether A12's MetaSRA ontology inputs can be pinned from dated archives, and whether `datatecnica/GenCDE` is still 404. This round answers both from public HTTP/API metadata only. No dump body was downloaded, no pipeline was rerun, and no gap closes.

## 0. Pre-registration (before the checks)

**Q1 (A12).** Does each of the eight ontology sources named by the fork's `ontology_name_to_url.json` (`sh-ikeda/MetaSRA-pipeline` `e0c99283`, file last changed 2024-04-02) have a dated release artifact on or before the Zenodo v1 cutoff 2025-02-24?
**Q2 (A12).** Does any public record fix the authors' ontology download date (the script stamps `{prefix}.{YY-MM-DD}.obo` locally)?
**Q3 (A02).** Is `github.com/datatecnica/GenCDE` still 404, and does any mirror hold the code (GitHub search, Zenodo, HuggingFace, DataCite, Wayback, Software Heritage, successor repo)?
**Falsifiers.** Q1 fails for a source if no pre-cutoff dated artifact exists. Q2 passes only with a published date/version. Q3 flips if the repo or a mirror returns the GenCDE code.
**Verdict rule.** A12 is `CLOSED — PINNED` only if Q2 is yes and every source has the exact product; a source without a dated artifact is `IRRECOVERABLE_ARCHIVE_DRIFT`; otherwise `OPEN — NARROWED`.

## 1. A12 — what is pinned already

- Code: fork `e0c99283f8a21f1224730e76eab88985f1507111` (2025-02-25), `bsllmner` `2f2bc0b0bfd38729878e1e6dd47d88bb5ef392e8`; Ikeda 2025 (PMC12205978 refs 33–34, accessed 21 May 2025) cites Software Heritage snapshots `swh:1:snp:2126fb67…` (fork) and `swh:1:snp:399cb613…` (bsllmner). Original `deweylab/MetaSRA-pipeline` is public.
- Environment: fork `Dockerfile` (`python:3.9-bookworm`; `marisa-trie nltk==3.8.1 rdflib xlsxwriter`; nltk `punkt`), bsllmner `Dockerfile` (`python:3.10-alpine`; `ollama pyyaml openai`), compose `shikeda/bsllmner:0.1.5` + `ollama/ollama:0.5.4`. Three pip packages and the base tag are unpinned — not fully reproducible.
- Window: bsllmner scripts Oct–Dec 2024 (paper cites Ollama/Llama accessed 17 Dec 2024); no ontology download date is published. **Q2 = no.**

## 2. A12 — dated pre-cutoff ontology artifacts (measured 2026-12-31)

| Source | Fork URL today | Latest dated artifact ≤ 2025-02-24 | Size / checksum | Exact product? |
| --- | --- | --- | --- | --- |
| UBERON | berkeleybop `ext.obo` **403**; Wayback last 200 2020-08-10 (`data-version: uberon/releases/2020-06-30/ext.owl`) | release `v2025-01-15` `uberon.obo` (GitHub asset; versioned PURL → 302) | 22,670,739 B | **no** — assets carry `uberon.obo`, no `ext.obo` |
| DOID | raw `master` 200 (mutable) | tag `v2025-02-03` `doid.obo` | 6,811,736 B | yes |
| EFO | `www.ebi.ac.uk/efo/efo.obo` 302 → GitHub `releases/download/current/efo.obo` | `v3.75.0` (2025-02-17) `efo.obo` | 63,473,640 B | yes |
| CVCL | `ftp.expasy.org` unreachable (timeout); Wayback last 200 2023-03-21 | Zenodo **14527217** “Cellosaurus release 51” (2024-12-19) `cellosaurus.obo` | 113,669,965 B; md5 `e6328a19442862668ac639f464aee0b0` | yes (rel 50 = 13742244; rel 52 = 2025-04-10) |
| CL | raw `master` 200 | release `v2025-02-13` `cl.obo` | 13,849,695 B | yes |
| CHEBI | ftp.ebi.ac.uk 443 refused from sandbox; http 200 (current rel 258, 2026-12-17) | legacy archive `rel244` `chebi.obo` (`purl.obolibrary.org/obo/chebi/244/chebi.obo`) | ~243 MB | yes (ChEBI 2.0 starts rel245; archive mtimes 2025-07/08 are migration dates; window release not verified) |
| UO | raw `master` 200 | release `v2023-05-23` / commit `a0849feb0535` (2023-05-25); `uo.obo` unchanged until 2026-01-09 | — | yes (unique content for the whole window) |
| ORDO | `.../last_version/ORDO_en_4.4.owl` **404** (Wayback 2025-01-17 = 404) | `previous_versions/ordo_orphanet_4.6.owl.zip` (diff 2024-12-03; current until 2025-06-26) | 3,269,398 B | **no** — archived zip, not raw `ORDO_en_4.4.owl`; fork URL broke when 4.5 shipped (2024-07-03) |
| Lexicon | `data.lhncbc.nlm.nih.gov/.../lexicon/2024/release/...` 200 | 2024 release, year-pinned URL | LEXICON 55,901,816 B (2024-08-28) | yes |

**Q1 = yes for 8/8 ontology sources and the 2024 lexicon. Q2 = no. Counts: 9 rows, 9 dated pre-cutoff, 7 exact product (6 ontologies + lexicon).**

## 3. A12 ruling

**A12 stays OPEN — NARROWED.** It is **not** `IRRECOVERABLE_ARCHIVE_DRIFT`: every source has a pre-cutoff dated archive, so a declared-snapshot replay of the 206/422 annotation files is feasible today. It cannot be `PINNED`: the authors' download date is unpublished and two original products no longer exist at their fork URLs (UBERON `ext.obo` 403; ORDO `last_version/ORDO_en_4.4.owl` 404 since 2024-07). Closing A12 needs one author-side fact (ontology download date or the local dated filenames) or an explicit director decision to accept the dated snapshot set above as the replay basis. No gap change: 15 = F7/A5/B3.

## 4. A02 — GenCDE re-check (measured 2026-12-31)

| Check | Result |
| --- | --- |
| GitHub API `repos/datatecnica/GenCDE` | **404** (2026-12-31T09:01:57Z); HTML 404, no redirect |
| GitHub org `datatecnica` | exists, **7 public repos** (genotools-server, Forge-Documentation, RoP_biomedical, biomedbench-suite, biomarker_gran_prix, p9004, skunk_networks) — no GenCDE |
| GitHub search `GenCDE` (repos; wide `gencde in:name,description,readme`) | 4 / 8 hits, 0 relevant |
| Zenodo `GenCDE` · DataCite `GenCDE` | 0 / 0 |
| HuggingFace models · datasets `GenCDE` | 0 / 0 |
| Wayback available + CDX `github.com/datatecnica/GenCDE` | no snapshots (`{}` / `[]`) |
| Software Heritage API | **UNVERIFIED** — anti-bot challenge (curl 403 HTML; browser session never finished loading) |
| Long 2026 Code availability (doi 10.1038/s41746-026-02795-z) | still names `github.com/datatecnica/GenCDE`; adds “The evolution of this code can also be found on our github at https://github.com/datatecnica/RoP_biomedical” |
| Successor `datatecnica/RoP_biomedical` | created 2026-05-13, AGPL-3.0, 206 blobs, 16 commits; `rop/` ingest/normalize code; **0** files matching prompt/GenCDE/eval/threshold; README never mentions GenCDE |
| HF dataset `DataTecnica/RoP_biomedical` | created 2026-05-13, DOI 10.57967/hf/8781 — 1.33M-CDE vocabulary evolution, not the 31-dataset evaluation snapshot |

**A02 stays OPEN — author-only.** The repository is gone with no mirror or archive copy; the successor repo is a different 2026 vocabulary project. Per the register rule (“re-check once; if absent mark author-only”), A02 is now recorded as author-only: the release SHA, prompts, thresholds and the evaluated 31-dataset snapshot exist only with the authors. Not closed; no gap change.

## 5. F01–F07 quick check

No F item was taken this wave. F01/F03/F04/F05/F07 need author-side records; F02 needs a full S-BIAD602 file-table walk (BioStudies API: 7,651 files, 25 per page = 307 pages, not cleanly tractable in a bounded step); F06 needs the BIA event timeline.

## 6. Negative controls and limits

- No ontology dump body was downloaded; sizes come from GitHub release assets, the Zenodo record file list and HTTP headers. A checksum exists only where upstream publishes one (Cellosaurus md5).
- Wayback “closest” can postdate the cutoff; only CDX rows with timestamp ≤ 2025-02-24 were counted.
- ORDO release notes give diff dates (4.4 2023-12-12, 4.5 2024-07-03, 4.6 2024-12-03, 4.7 2025-06-26), used as version boundaries.
- Software Heritage could not be queried; the two SWH snapshot ids above are quoted from the PMC XML, not re-verified there.
- No email, login or author contact; Notion ledger appended and read back.

## 7. Verification and reproduction

```bash
python3 analysis/p77_w75_a12_a02_provenance_court.py --write analysis/p77_w75_a12_a02_receipt.json
python3 -m unittest discover -s analysis -p 'test_p77_*.py'   # 261 tests = 252 + 9 W75
```

Receipt: [analysis/p77_w75_a12_a02_receipt.json](../analysis/p77_w75_a12_a02_receipt.json) · Module: [analysis/p77_w75_a12_a02_provenance_court.py](../analysis/p77_w75_a12_a02_provenance_court.py) · Tests: [analysis/test_p77_w75_a12_a02_provenance_court.py](../analysis/test_p77_w75_a12_a02_provenance_court.py)

## 8. Next decisive test (one)

A08 remains the top gate (owner decision to send the W69 request). For A12 the cheapest decisive step is one line to the Ikeda authors asking for the ontology download date (local `{prefix}.{YY-MM-DD}.obo` names), or a director decision to accept the dated snapshot set above as the replay basis.

Role: Scout | Item: W75 — A12 ontology snapshot pin court and A02 GenCDE re-check
HEAD: 3783979 -> W75 commits (main)
Did: dated pre-cutoff artifacts for 8/8 ontology sources + 2024 lexicon (Uberon v2025-01-15, DOID v2025-02-03, EFO v3.75.0, Cellosaurus rel51 Zenodo 14527217, CL v2025-02-13, ChEBI rel244, UO 2023-05-23 frozen to 2026-01-09, ORDO 4.6 zip); environment only partly pinned; run date unpublished -> OPEN — NARROWED. A02 GenCDE still 404, no mirror, successor RoP_biomedical 2026-05-13 -> OPEN — author-only.
Checks: 9 new W75 tests; receipt equals builder; gap register unchanged 15 = F7/A5/B3
HOLD/UNVERIFIED: no dump body; Software Heritage unqueried; ChEBI window release not verified; F01–F07 not attempted
Next decisive test / user action: owner approval to send the W69 A08 request (optionally an A12 ontology-date question to Ikeda et al.)
