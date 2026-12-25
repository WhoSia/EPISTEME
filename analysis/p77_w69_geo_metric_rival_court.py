"""W69: does any other workbook GEO block reproduce the published GEO F(2,10)~1.08, p=.439?

Uses the same six-row (3 cancers x 2 queries) block construction that recovers the
published BioSample F(2,10)=27.68 from the BioSample - GPT-4 recall sheet as a
positive control, then checks every GEO sheet and the precision/F1 columns.
Conditional workbook replay only: no author run, model call or raw 6x3 table.
"""
import hashlib, json, sys
from pathlib import Path
from p77_w68_zero_support_statistics import read_sheet_grid, ROW_GROUPS, calculate, XLSX_SHA

GEO_SHEETS = ('geo-gpt4', 'Geo-llama3', 'Geo-medllama')
BIOSAMPLE_CONTROL = ('BioSample - GPT-4', 'recall')
METRIC_COLS = {'precision': (1, 5), 'recall': (2, 6), 'f1': (3, 7)}
PUBLISHED_GEO = (1.08, .439)
PUBLISHED_BIOSAMPLE = (27.68, .0001)
F_HALF = .005
P_HALF = .0005


def within_display_rounding(F, p, reported_F, reported_p, f_half=F_HALF, p_half=P_HALF):
    return abs(F - reported_F) <= f_half and abs(p - reported_p) <= p_half


def block(grid, cols):
    return [[grid[r-1][c] for r in group] for group in ROW_GROUPS for c in cols]


def audit(xlsx_path):
    if hashlib.sha256(Path(xlsx_path).read_bytes()).hexdigest() != XLSX_SHA:
        raise ValueError('Pinned XLSX SHA mismatch')
    blocks = {}
    for sheet in GEO_SHEETS + (BIOSAMPLE_CONTROL[0],):
        grid = read_sheet_grid(xlsx_path, sheet, 28, 8)
        for metric, cols in METRIC_COLS.items():
            try:
                r = calculate(block(grid, cols))
            except (TypeError, ValueError) as exc:
                blocks[sheet + ':' + metric] = {'status': 'not computable', 'reason': str(exc)}
                continue
            blocks[sheet + ':' + metric] = {
                'status': 'computed', 'F': r['F'], 'df': r['df'], 'p': r['p'],
                'friedman': r['friedman'],
                'matches_published_GEO': sheet in GEO_SHEETS and within_display_rounding(r['F'], r['p'], *PUBLISHED_GEO)}
    control = blocks[BIOSAMPLE_CONTROL[0] + ':' + BIOSAMPLE_CONTROL[1]]
    geo_matches = sorted(k for k, v in blocks.items() if v.get('matches_published_GEO'))
    return {'xlsx_sha256': XLSX_SHA, 'published_GEO_F_p': list(PUBLISHED_GEO),
            'published_BioSample_F_p': list(PUBLISHED_BIOSAMPLE),
            'blocks': blocks, 'geo_blocks_matching_published_GEO': geo_matches,
            'biosample_positive_control': {
                'block': BIOSAMPLE_CONTROL[0] + ':' + BIOSAMPLE_CONTROL[1],
                'F': control.get('F'), 'p': control.get('p'),
                'matches_published_BioSample': within_display_rounding(
                    control.get('F', float('nan')), control.get('p', float('nan')), *PUBLISHED_BIOSAMPLE)},
            'warning': 'Display-rounding match on the same six-row block construction; no author 6x3 table, run ID or model identity identified.'}


if __name__ == '__main__':
    print(json.dumps(audit(sys.argv[1]), indent=2))
