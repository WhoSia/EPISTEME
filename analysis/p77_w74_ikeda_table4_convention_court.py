"""W74 — Ikeda et al. 2025 Table 4 multi-term convention court (A10).
Recomputes Table 4 (GigaScience giaf070, PMC12205978) from the archived Zenodo v1
evaluation files (doi:10.5281/zenodo.14881142): multi-term MetaSRA outputs scored
as one raw CVCL prediction or as unmapped ("not unique", the authors'
metasraout2evaltable.awk convention). W51 MD5 pins are verified first.
Usage: python3 p77_w74_ikeda_table4_convention_court.py DIR [--write OUT]
"""
import csv, hashlib, json, sys
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
PREFIX = "biosample_cellosaurus_mapping_"
FILES = {  # W51 pins: Zenodo v1 (2025-02-24) MD5, bytes
    "gold_standard.tsv": ("c9edfb4bea76656a22dd095b0d1eb4d3", 22233), "result_metasra.tsv": ("1b06e0478a3014fa99991d7901c16db4", 47781),
    "result_llm_assisted.tsv": ("90a11f62706353f226c9d36d161080d8", 577624), "testset.json": ("ae35e7a975c397b13fb729d3e76adedd", 1812140)}
PRINTED = {  # Table 4: cell line accuracy/coverage, non-cell line precision/recall
    "metasra": {"accuracy": "0.903", "coverage": "0.721", "precision": "0.782", "recall": "0.937"},
    "llm_assisted": {"accuracy": "0.923", "coverage": "0.930", "precision": "0.940", "recall": "0.934"}}
r3 = lambda v: v.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP)
s6 = lambda v: v.quantize(Decimal("0.000001"))
def load(directory):
    fixity, tables = {}, {}
    for name, (md5, size) in FILES.items():
        data = (Path(directory) / (PREFIX + name)).read_bytes()
        if len(data) != size or hashlib.md5(data).hexdigest() != md5:
            raise ValueError(f"{name}: pin mismatch")
        fixity[name] = {"bytes": len(data), "md5": md5, "sha256": hashlib.sha256(data).hexdigest()}
        if name.endswith(".tsv"):
            with (Path(directory) / (PREFIX + name)).open(encoding="utf-8", newline="") as stream:
                tables[name] = {r["BioSample ID"].strip(): r for r in csv.DictReader(stream, delimiter="\t")}
    return tables, fixity
def category(gold_id, out):
    if gold_id:
        return "correct_id" if out == gold_id else ("missed_id" if not out else "wrong_id")
    return "correct_blank" if not out else "unexpected_id"
def counts(gold, outputs):
    return dict(Counter(category(row["mapping answer ID"].strip(), outputs[k]) for k, row in gold.items()))
def metrics(c):
    cid, wrong, missed, blank, unexpected = (c.get("correct_id", 0), c.get("wrong_id", 0), c.get("missed_id", 0), c.get("correct_blank", 0), c.get("unexpected_id", 0))
    div = lambda n, d: s6(Decimal(n) / Decimal(d)) if d else None
    return {"accuracy": div(cid, cid + wrong + unexpected), "coverage": div(cid, cid + wrong + missed),
            "precision": div(blank, blank + missed), "recall": div(blank, blank + unexpected)}
def implied_solutions(gid, blank):
    t, hits = PRINTED["metasra"], []
    for cid in range(gid + 1):
        if r3(Decimal(cid) / gid) != Decimal(t["coverage"]): continue
        for b in range(blank + 1):
            if r3(Decimal(b) / blank) != Decimal(t["recall"]): continue
            for m in range(gid - cid + 1):
                if r3(Decimal(b) / (b + m)) != Decimal(t["precision"]): continue
                w = gid - cid - m + blank - b
                if r3(Decimal(cid) / (cid + w)) == Decimal(t["accuracy"]): hits.append([cid, w, b, m])
    return hits
def build_receipt(directory):
    tables, fixity = load(directory)
    gold = tables["gold_standard.tsv"]
    raw = {k: r["Mapped Cellosaurus term ID"].strip() for k, r in tables["result_metasra.tsv"].items()}
    nu = {k: ("" if "," in v else v) for k, v in raw.items()}
    llm = {k: r["Final output"].strip() for k, r in tables["result_llm_assisted.tsv"].items()}
    cr, cn, cl = counts(gold, raw), counts(gold, nu), counts(gold, llm)
    mr, mn, ml = metrics(cr), metrics(cn), metrics(cl)
    multi = sorted(k for k, v in raw.items() if "," in v)
    gid, blank = sum(cr.get(k, 0) for k in ("correct_id", "wrong_id", "missed_id")), sum(cr.get(k, 0) for k in ("correct_blank", "unexpected_id"))
    ok = lambda m, p: all(r3(m[k]) == Decimal(p[k]) for k in p)
    s = lambda m: {k: str(v) for k, v in m.items()}
    return {
        "work_item": "W74: Ikeda et al. 2025 Table 4 multi-term convention court (A10)",
        "date": "2026-12-31", "role": "Verifier", "base_commit": "857d268e", "inputs": fixity,
        "published": {"source": "Ikeda et al. 2025 GigaScience giaf070, PMC12205978, Table 4 + Methods 'Evaluation score calculation'", "table4": PRINTED},
        "gold_totals": {"cell_line_entries": gid, "non_cell_line_entries": blank, "total": len(gold)},
        "metasra_raw_multi_term_scored_as_cvcl": {"counts": cr, "metrics": s(mr), "match": ok(mr, PRINTED["metasra"])},
        "metasra_not_unique_unmapped": {"counts": cn, "metrics": s(mn), "match": ok(mn, PRINTED["metasra"])},
        "llm_assisted_final_output": {"counts": cl, "metrics": s(ml), "match": ok(ml, PRINTED["llm_assisted"])},
        "multi_term_rows": {"n": len(multi), "accessions": multi, "by_raw_category": dict(Counter(category(gold[k]["mapping answer ID"].strip(), raw[k]) for k in multi))},
        "implied_integer_solutions_metasra_row": implied_solutions(gid, blank),
        "author_awk_run": {
            "repo": "sh-ikeda/bsllmner", "commit": "2f2bc0b0bfd38729878e1e6dd47d88bb5ef392e8",
            "blobs": ["calc_accuracy.awk 04250f685d45bb44dace7d46473da589181007cd", "calc_coverage.awk eb62ae77d2d633be8ef366c7ad59bd074a6cd17e", "metasraout2evaltable.awk 0161e99488663127111c6efb19a853e673c5151f"],
            "metasra_raw": [0.866935, 0.795455, 0.721477, 0.927152], "metasra_not_unique": [0.903361, 0.781768, 0.721477, 0.937086], "llm_final_output": [0.923333, 0.94, 0.92953, 0.933775],
            "metric_order": ["accuracy_for_CVCL", "accuracy_for_not_CVCL", "coverage_for_CVCL", "coverage_for_not_CVCL"]},
        "gap_change": "A10 closed: Table 4 MetaSRA row reproduced 4/4 and LLM row 4/4 from Zenodo v1 output under the authors' not-unique convention; 16 -> 15 = F7/A5/B3",
        "gap_register": "15 = F7/A5/B3 (F01-F07, A02, A03, A04, A08, A12, B04, B05, B06)",
        "not_executed": ["MetaSRA pipeline rerun", "ontology dump download (A12 stays open)", "author contact", "Supplementary Table S1 per-experiment check"]}
def dump_receipt(r):
    """Top-level key per line; a long nested dict expands one level (lists stay inline)."""
    out = ["{"]
    for i, (k, v) in enumerate(r.items()):
        tail = "," if i < len(r) - 1 else ""
        flat = json.dumps(v, ensure_ascii=False, separators=(", ", ": "))
        if isinstance(v, dict) and len(flat) > 110:
            rows = [f'    {json.dumps(sk)}: {json.dumps(sv, ensure_ascii=False, separators=(", ", ": "))}' for sk, sv in v.items()]
            out.append(f'  {json.dumps(k)}: {{\n' + ",\n".join(rows) + f'\n  }}{tail}')
        else: out.append(f'  {json.dumps(k)}: {flat}{tail}')
    return "\n".join(out + ["}"])
if __name__ == "__main__":
    if len(sys.argv) not in (2, 4) or (len(sys.argv) == 4 and sys.argv[2] != "--write"): sys.exit(__doc__)
    text = dump_receipt(build_receipt(sys.argv[1])) + "\n"
    if len(sys.argv) == 4:
        Path(sys.argv[3]).write_text(text, encoding="utf-8")
    print(text)
