"""W75 — A12 MetaSRA ontology snapshot pin court and A02 GenCDE provenance re-check.
Measured 2026-12-31 from public HTTP/API metadata only (no dump body downloaded); A12 = exact
MetaSRA ontology dumps, initial source snapshot, execution environment; A02 = GenCDE exact release
SHA, models/prompts/thresholds and evaluated 31-dataset snapshot. Usage: ...py [--write OUT.json]
"""
import json
import sys
from pathlib import Path
CUTOFF = "2025-02-24"
GAP_REGISTER = "15 = F7/A5/B3 (F01-F07, A02, A03, A04, A08, A12, B04, B05, B06)"
ONTOLOGY_ROWS = [
    {"id": "UBERON", "fork_url": "http://ontologies.berkeleybop.org/uberon/ext.obo", "fork_url_http": "403", "dated_pre_cutoff": True, "exact_product": False, "date": "2025-01-15", "artifact": "uberon v2025-01-15 uberon.obo", "url": "https://github.com/obophenotype/uberon/releases/download/v2025-01-15/uberon.obo", "size_bytes": 22670739, "checksum": None, "note": "berkeleybop ext.obo dead (403); Wayback last 200 2020-08-10 (data-version uberon/releases/2020-06-30/ext.owl); release assets carry uberon.obo, no ext.obo; prior v2024-11-25; PURL /obo/uberon/releases/2025-01-15/uberon.obo -> 302"},
    {"id": "DOID", "fork_url": "https://raw.githubusercontent.com/DiseaseOntology/HumanDiseaseOntology/master/src/ontology/doid.obo", "fork_url_http": "200", "dated_pre_cutoff": True, "exact_product": True, "date": "2025-02-03", "artifact": "release tag v2025-02-03 doid.obo", "url": "https://raw.githubusercontent.com/DiseaseOntology/HumanDiseaseOntology/v2025-02-03/src/ontology/doid.obo", "size_bytes": 6811736, "checksum": None, "note": "master mutable; versioned PURL /obo/doid/releases/2025-02-03/doid.obo -> 302; prior v2025-01-31"},
    {"id": "EFO", "fork_url": "https://www.ebi.ac.uk/efo/efo.obo", "fork_url_http": "302->github releases/download/current/efo.obo", "dated_pre_cutoff": True, "exact_product": True, "date": "2025-02-17", "artifact": "EFO v3.75.0 efo.obo", "url": "https://github.com/EBISPOT/efo/releases/download/v3.75.0/efo.obo", "size_bytes": 63473640, "checksum": None, "note": "current tag is mutable; prior v3.74.0 (2025-01-15)"},
    {"id": "CVCL", "fork_url": "ftp://ftp.expasy.org/databases/cellosaurus/cellosaurus.obo", "fork_url_http": "timeout (ftp host); Wayback last 200 2023-03-21, 2024-04-16 301", "dated_pre_cutoff": True, "exact_product": True, "date": "2024-12-19", "artifact": "Cellosaurus release 51 (Zenodo 14527217) cellosaurus.obo", "url": "https://zenodo.org/records/14527217", "size_bytes": 113669965, "checksum": "md5:e6328a19442862668ac639f464aee0b0", "note": "release 50 Zenodo 13742244 (2024-09-10) md5 207eaa140c727f118855221c781d82f6; release 52 (2025-04-10)"},
    {"id": "CL", "fork_url": "https://raw.githubusercontent.com/obophenotype/cell-ontology/master/cl.obo", "fork_url_http": "200", "dated_pre_cutoff": True, "exact_product": True, "date": "2025-02-13", "artifact": "CL v2025-02-13 cl.obo", "url": "https://github.com/obophenotype/cell-ontology/releases/download/v2025-02-13/cl.obo", "size_bytes": 13849695, "checksum": None, "note": "master mutable; versioned PURL /obo/cl/releases/2025-02-13/cl.obo -> 302; prior v2025-01-08"},
    {"id": "CHEBI", "fork_url": "ftp://ftp.ebi.ac.uk/pub/databases/chebi/ontology/chebi.obo", "fork_url_http": "https 443 refused from sandbox; http 80 200 (current release 258, 2026-12-17)", "dated_pre_cutoff": True, "exact_product": True, "date": "rel244", "artifact": "ChEBI legacy archive rel244 chebi.obo (last ChEBI 1.0 release)", "url": "https://purl.obolibrary.org/obo/chebi/244/chebi.obo", "size_bytes": None, "checksum": None, "note": "listing ~243 MB; ChEBI 2.0 starts rel245; archive mtimes 2025-07/08 are migration dates; window-current release not verified"},
    {"id": "UO", "fork_url": "https://raw.githubusercontent.com/bio-ontology-research-group/unit-ontology/master/uo.obo", "fork_url_http": "200", "dated_pre_cutoff": True, "exact_product": True, "date": "2023-05-23", "artifact": "UO release v2023-05-23 / commit a0849feb0535 (2023-05-25); uo.obo unchanged until 2026-01-09", "url": "https://purl.obolibrary.org/obo/uo/releases/2023-05-23/uo.obo", "size_bytes": None, "checksum": None, "note": "unique content for any run date 2023-05-25..2026-01-09; next commit e124636a 2026-01-09"},
    {"id": "ORDO", "fork_url": "https://www.orphadata.com/data/ontologies/ordo/last_version/ORDO_en_4.4.owl", "fork_url_http": "404 (Wayback 2025-01-17 404)", "dated_pre_cutoff": True, "exact_product": False, "date": "2024-12-03", "artifact": "ORDO 4.6 previous_versions zip (diff 2024-12-03; current until 2025-06-26)", "url": "https://www.orphadata.com/data/ontologies/ordo/previous_versions/ordo_orphanet_4.6.owl.zip", "size_bytes": 3269398, "checksum": None, "note": "4.4 zip 3,385,211 B (2023-12-12); 4.5 diff 2024-07-03; 4.7 diff 2025-06-26; fork URL named 4.4 under last_version, 404 since 2024-07"},
    {"id": "LEXICON", "fork_url": "https://data.lhncbc.nlm.nih.gov/public/lsg/lexicon/2024/release/LEX_DOC/LEXICON", "fork_url_http": "200", "dated_pre_cutoff": True, "exact_product": True, "date": "2024-08-28", "artifact": "NIH SPECIALIST Lexicon 2024 release (year-pinned URL; 5 files)", "url": "https://data.lhncbc.nlm.nih.gov/public/lsg/lexicon/2024/release/LEX_DOC/LEXICON", "size_bytes": 55901816, "checksum": None, "note": "LEXICON 55,901,816 B last-modified 2024-08-28; LEXICON/LRAGR/LRNOM/LRSPL/LRTRM"},
]
A02_CHECKS = [
    {"check": "github_api_repo", "url": "https://api.github.com/repos/datatecnica/GenCDE", "http": 404, "observed": "2026-12-31T09:01:57Z"},
    {"check": "github_html", "url": "https://github.com/datatecnica/GenCDE", "http": 404, "note": "no redirect"},
    {"check": "github_org", "url": "https://api.github.com/orgs/datatecnica/repos", "http": 200, "public_repos": 7, "gencde_present": False, "names": "genotools-server, Forge-Documentation, RoP_biomedical, biomedbench-suite, biomarker_gran_prix, p9004, skunk_networks"},
    {"check": "github_search_repos", "query": "GenCDE", "total": 4, "relevant": 0},
    {"check": "github_search_repos_wide", "query": "gencde in:name,description,readme", "total": 8, "relevant": 0},
    {"check": "zenodo_search", "query": "GenCDE", "total": 0},
    {"check": "huggingface_models", "query": "GenCDE", "hits": 0},
    {"check": "huggingface_datasets", "query": "GenCDE", "hits": 0},
    {"check": "datacite_search", "query": "GenCDE", "total": 0},
    {"check": "wayback_available", "url": "github.com/datatecnica/GenCDE", "archived_snapshots": 0},
    {"check": "wayback_cdx", "url": "github.com/datatecnica/GenCDE", "rows": 0},
    {"check": "software_heritage", "status": "UNVERIFIED: API behind anti-bot challenge (curl 403 HTML; browser session readyState loading after ~90 s)"},
    {"check": "long2026_code_availability", "url": "https://doi.org/10.1038/s41746-026-02795-z", "http": 200, "names_gencde": True, "points_to_successor": True},
    {"check": "successor_repo", "url": "https://github.com/datatecnica/RoP_biomedical", "created": "2026-05-13T21:08:18Z", "license": "AGPL-3.0", "blobs": 206, "commits": 16, "prompt_or_gencde_eval_files": 0},
    {"check": "successor_hf_dataset", "url": "https://huggingface.co/datasets/DataTecnica/RoP_biomedical", "created": "2026-05-13T21:22:59Z", "doi": "10.57967/hf/8781", "note": "1.33M-CDE vocabulary evolution, not the 31-dataset evaluation snapshot"},
]
def a12_verdict(rows, run_date_published):
    missing = sorted(r["id"] for r in rows if not r["dated_pre_cutoff"])
    if missing: return "IRRECOVERABLE_ARCHIVE_DRIFT (" + ",".join(missing) + ")"
    if run_date_published and all(r["exact_product"] for r in rows): return "CLOSED — PINNED"
    return "OPEN — NARROWED"
def a02_verdict(github_status, mirror_hits):
    if github_status == 200: return "CLOSED — repository located"
    if mirror_hits: return "OPEN — NARROWED (mirror candidate)"
    return "OPEN — author-only (404; no Zenodo/HF/DataCite/Wayback copy)"
def build_receipt():
    ont = [r for r in ONTOLOGY_ROWS if r["id"] != "LEXICON"]
    return {
        "work_item": "W75: A12 MetaSRA ontology snapshot pin court and A02 GenCDE provenance re-check",
        "date": "2026-12-31", "role": "Scout", "base_commit": "37839790616bcfb6ab7af7f7cd1fcc966af90aa4",
        "method": "public HTTP/API metadata only on 2026-12-31 from the run sandbox: GitHub API (gh/curl), Zenodo API, DataCite, HuggingFace API, archive.org Wayback available/CDX, NCBI eutils, raw HTTP headers; no ontology dump body downloaded; no login, no email, no author contact",
        "a12": {
            "gap_definition": "Exact MetaSRA ontology dumps, initial source snapshot, execution environment (W56 register line; replay 206/422 records and mismatches)",
            "cutoff": "2025-02-24 = Zenodo v1 record 14881142 publication date (W51/W74 pins)",
            "code_pins": {"fork": "sh-ikeda/MetaSRA-pipeline e0c99283f8a21f1224730e76eab88985f1507111 (2025-02-25)", "fork_swh_snapshot": "swh:1:snp:2126fb67539df419ddac5fceb3b0a6793b0ec1f5", "bsllmner": "sh-ikeda/bsllmner 2f2bc0b0bfd38729878e1e6dd47d88bb5ef392e8 (2025-05-20)", "bsllmner_swh_snapshot": "swh:1:snp:399cb613f96a8db30e3eb6b4d765cf4d82ef6e0d", "paper_cites_swh_accessed": "21 May 2025 (Ikeda 2025 PMC12205978 refs 33-34)", "ontology_url_file_last_changed": "d6aef8d 2024-04-02; fork Dockerfile last changed 40d91b4 2024-12-30", "original_repo": "deweylab/MetaSRA-pipeline public, head ebf7c9e4eb 2026-12-21"},
            "environment": {"fork_dockerfile": "FROM python:3.9-bookworm; pip3 install marisa-trie nltk==3.8.1 rdflib xlsxwriter; nltk punkt; ENTRYPOINT run_pipeline.py", "bsllmner_dockerfile": "FROM python:3.10-alpine; pip3 install ollama pyyaml openai; apk add git", "docker_compose_images": "shikeda/bsllmner:0.1.5; ollama/ollama:0.5.4", "pinned_fully": False, "note": "base image tag mutable; marisa-trie, rdflib, xlsxwriter, ollama, pyyaml, openai unpinned"},
            "run_date_published": False,
            "window_evidence": "bsllmner first commit 2024-03-12, scripts 2024-10-10..2024-12-19; paper cites Ollama/Llama accessed 17 Dec 2024; no ontology download date published; download script stamps the local date in filenames only",
            "rows": ONTOLOGY_ROWS,
            "counts": {"ontology_sources": len(ont), "dated_pre_cutoff": sum(r["dated_pre_cutoff"] for r in ont), "exact_product": sum(r["exact_product"] for r in ont), "rows_including_lexicon": len(ONTOLOGY_ROWS)},
            "verdict": a12_verdict(ONTOLOGY_ROWS, False),
            "irrecoverable_archive_drift": False,
            "blocking_condition": "exact dump identity needs the authors' ontology download date (or the local {prefix}.{YY-MM-DD}.obo files); dated pre-cutoff archives exist for all 8 sources and the 2024 lexicon, so a declared-snapshot replay is possible but the exact set is not uniquely identified; UBERON ext.obo (berkeleybop) is gone and the ORDO 4.4 last_version URL is 404 since 2024-07",
        },
        "a02": {
            "gap_definition": "GenCDE exact release SHA, models/prompts/thresholds and evaluated 31-dataset snapshot (route github.com/datatecnica/GenCDE; previously 404)",
            "checks": A02_CHECKS, "mirror_hits": 0, "verdict": a02_verdict(404, 0),
            "blocking_condition": "exact release SHA, prompts, thresholds and the evaluated 31-dataset snapshot are author-only; public repository is 404 with no Zenodo/HF/DataCite/Wayback copy; Software Heritage could not be queried (anti-bot challenge); successor datatecnica/RoP_biomedical (2026-05-13) is a different vocabulary build pipeline",
        },
        "gap_change": "none", "gap_register": GAP_REGISTER,
        "not_executed": ["ontology dump body download", "ontology pipeline rerun", "MetaSRA replay", "email or author contact", "login", "no change to A08"],
    }
def dump_receipt(r):
    """Top-level dicts expand one level; list-of-dicts values go one JSON object per line."""
    out, items = ["{"], list(r.items())
    for i, (k, v) in enumerate(items):
        tail = "," if i < len(items) - 1 else ""
        if isinstance(v, dict) and len(json.dumps(v, ensure_ascii=False)) > 100:
            out.append(f'  {json.dumps(k)}: {{')
            sub = list(v.items())
            for j, (sk, sv) in enumerate(sub):
                t2 = "," if j < len(sub) - 1 else ""
                if isinstance(sv, list) and sv and isinstance(sv[0], dict):
                    out.append(f'    {json.dumps(sk)}: [')
                    for n, row in enumerate(sv):
                        out.append("      " + json.dumps(row, ensure_ascii=False, separators=(",", ":")) + ("," if n < len(sv) - 1 else ""))
                    out.append(f'    ]{t2}')
                else:
                    out.append(f'    {json.dumps(sk)}: {json.dumps(sv, ensure_ascii=False, separators=(",", ":"))}{t2}')
            out.append(f'  }}{tail}')
        else:
            out.append(f'  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False, separators=(",", ":"))}{tail}')
    return "\n".join(out + ["}"])
if __name__ == "__main__":
    if len(sys.argv) not in (1, 3) or (len(sys.argv) == 3 and sys.argv[1] != "--write"): sys.exit(__doc__)
    text = dump_receipt(build_receipt()) + "\n"
    if len(sys.argv) == 3: Path(sys.argv[2]).write_text(text, encoding="utf-8")
    print(text)
