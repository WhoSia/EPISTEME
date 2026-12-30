"""W68: sensitivity to a zero-positive query in the original published workbook.

Reads the pinned XLSX with the standard library (zipfile + ElementTree), not a
spreadsheet reconstructed from the printed paper, and not an undeclared
workbook package. All model identities remain ambiguous: geo-gpt4 sheet rows
say Llama3. This is a conditional workbook replay.
"""
import hashlib, json, math, sys, zipfile
from pathlib import Path
import xml.etree.ElementTree as ET
from p77_w68_label_rule_replay import SHA, records
from p77_w67_anova_numeric_court import f_survival_numerator_df2
import episteme_kernels

XLSX_SHA = '3c95456d42326dba210c0943489988895ffeba2ac09eb3d0e84124e54fcfb935'
ROW_GROUPS = ((5,6,7),(18,19,20),(26,27,28))
NS = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships',
      'p': 'http://schemas.openxmlformats.org/package/2006/relationships'}


def _col_index(ref):
    n = 0
    for ch in ref:
        if ch.isalpha():
            n = n*26 + (ord(ch.upper())-64)
        elif ch.isdigit():
            break
    if n == 0:
        raise ValueError('Cell reference without column: ' + ref)
    return n-1


def read_sheet_grid(path, sheet_name, nrows, ncols):
    """Return an nrows x ncols grid (0-based) of the named sheet's cell values."""
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError('XLSX CRC mismatch')
        wb = ET.fromstring(z.read('xl/workbook.xml'))
        rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        rid = None
        for sh in wb.findall('m:sheets/m:sheet', NS):
            if sh.get('name') == sheet_name:
                rid = sh.get('{%s}id' % NS['r'])
                break
        if rid is None:
            raise ValueError('Sheet not found: ' + sheet_name)
        target = None
        for rel in rels.findall('p:Relationship', NS):
            if rel.get('Id') == rid:
                target = rel.get('Target')
                break
        if target is None:
            raise ValueError('Sheet relationship not found: ' + sheet_name)
        target = target.lstrip('/')
        if not target.startswith('xl/'):
            target = 'xl/' + target
        shared = []
        if 'xl/sharedStrings.xml' in z.namelist():
            sst = ET.fromstring(z.read('xl/sharedStrings.xml'))
            for si in sst.findall('m:si', NS):
                shared.append(''.join(t.text or '' for t in si.iter('{%s}t' % NS['m'])))
        root = ET.fromstring(z.read(target))
    grid = [[None]*ncols for _ in range(nrows)]
    for c in root.findall('m:sheetData/m:row/m:c', NS):
        ref = c.get('r')
        if not ref:
            continue
        row = int(''.join(ch for ch in ref if ch.isdigit())) - 1
        col = _col_index(ref)
        if not (0 <= row < nrows and 0 <= col < ncols):
            continue
        t = c.get('t')
        v = c.find('m:v', NS)
        if t == 's':
            if v is not None and v.text is not None:
                grid[row][col] = shared[int(v.text)]
        elif t == 'inlineStr':
            is_el = c.find('m:is', NS)
            if is_el is not None:
                grid[row][col] = ''.join(tt.text or '' for tt in is_el.iter('{%s}t' % NS['m']))
        elif t == 'str':
            grid[row][col] = v.text if v is not None else None
        elif t == 'b':
            grid[row][col] = (v.text == '1') if v is not None else None
        elif v is not None and v.text not in (None, ''):
            try:
                grid[row][col] = float(v.text)
            except ValueError:
                grid[row][col] = v.text
    return grid


def recall_matrix(grid):
    matrix = [[grid[r-1][c] for r in group] for group in ROW_GROUPS for c in (2, 6)]
    if any(v is None or isinstance(v, str) for row in matrix for v in row):
        raise ValueError('Missing numeric recall cell in geo-gpt4')
    return matrix


def calculate_python(matrix):
    x = [[float(v) for v in row] for row in matrix]
    if len(x) < 2 or any(len(row) != 3 for row in x) or not all(
            math.isfinite(v) and 0 <= v <= 1 for row in x for v in row):
        raise ValueError('Expected finite recall triples in [0,1]')
    n, k = len(x), 3
    grand = sum(sum(r) for r in x)/(n*k)
    col_means = [sum(r[j] for r in x)/n for j in range(k)]
    row_means = [sum(r)/k for r in x]
    ss_m = n*sum((m-grand)**2 for m in col_means)
    ss_e = sum((x[i][j]-col_means[j]-row_means[i]+grand)**2 for i in range(n) for j in range(k))
    if ss_e <= 0:
        raise ValueError('No estimable residual variance')
    stat = (ss_m/(k-1))/(ss_e/((n-1)*(k-1)))
    # Tie-corrected Friedman with mid-ranks; chi-square df = k-1 = 2, sf = exp(-x/2).
    ranks = [0.0]*k
    tie_sum = 0
    for r in x:
        order = sorted(range(k), key=lambda j: r[j])
        i = 0
        while i < k:
            j = i
            while j+1 < k and r[order[j+1]] == r[order[i]]:
                j += 1
            avg = (i+j)/2 + 1
            for t in range(i, j+1):
                ranks[order[t]] += avg
            tie_sum += (j-i+1)**3 - (j-i+1)
            i = j+1
    chi = 12/(n*k*(k+1))*sum(v*v for v in ranks) - 3*n*(k+1)
    denom = 1 - tie_sum/(n*(k**3-k))
    if denom <= 0:
        raise ValueError('Tie correction denominator nonpositive')
    friedman = chi/denom
    return {'means': col_means, 'F': float(stat), 'df': [k-1, (n-1)*(k-1)],
            'p': float(f_survival_numerator_df2(stat, (n-1)*(k-1))),
            'friedman': float(friedman), 'friedman_p': float(math.exp(-friedman/2.0))}


def calculate(matrix):
    """Return calculate_python(matrix), using the Rust kernel when it is available."""
    native = episteme_kernels.calculate(matrix)
    if native is not None:
        return native
    return calculate_python(matrix)


def calculate_many(matrices):
    """Return calculate() results for matrices that share one row count.

    An entry is None where calculate_python would raise ValueError (no
    residual variance or a non-positive tie-correction denominator).
    """
    matrices = list(matrices)
    if not matrices:
        return []
    native = episteme_kernels.calculate_many(matrices)
    if native is not None:
        return native
    results = []
    for matrix in matrices:
        try:
            results.append(calculate_python(matrix))
        except ValueError:
            results.append(None)
    return results


def audit(zip_path, xlsx_path):
    for path, expected in ((zip_path, SHA), (xlsx_path, XLSX_SHA)):
        if hashlib.sha256(Path(path).read_bytes()).hexdigest() != expected:
            raise ValueError('Pinned source SHA mismatch')
    with zipfile.ZipFile(zip_path) as z:
        if z.testzip() is not None:
            raise ValueError('ZIP CRC mismatch')
        labels = z.read('Data/annotated_800_geo_simple_ovary.txt').decode('utf-8-sig').splitlines()
        rows = records(z.read('Data/ovarian_cancer_gpt4_geo_output.json'))
        if len(labels) != 800 or len(rows) != 800:
            raise ValueError('Expected 800 rows')
        pos = labels.count('blood')
        hits = {layer: sum(r[layer].get('tissue') == 'blood' for r in rows)
                for layer in ('BioSample', 'LLM', 'LLM+CEDAR')}
    grid = read_sheet_grid(xlsx_path, 'geo-gpt4', 28, 8)
    matrix = recall_matrix(grid)
    cell_labels = [grid[r-1][0] for r in ROW_GROUPS[0]]
    if pos != 0 or any(hits.values()) or matrix[1] != [0, 0, 0]:
        raise ValueError('Pinned zero-support witness not reproduced')
    return {'zip_sha256': SHA, 'xlsx_sha256': XLSX_SHA, 'released_blood_positive_labels': pos,
            'released_blood_exact_retrieval_counts': hits, 'workbook_sheet': 'geo-gpt4',
            'workbook_method_cell_labels': cell_labels,
            'workbook_recall_matrix': matrix, 'zero_support_recall_cells': 'G5:G7',
            'all_six': calculate(matrix), 'omit_ovarian_blood': calculate(matrix[:1]+matrix[2:]),
            'warning': 'Undefined recall (0/0) for released ovarian GEO blood. Zero-filling can be an explicit convention; no author run/cell linkage established. Omitting this row is a sensitivity analysis, not a correction of the paper. Sheet title and row model labels disagree.'}


if __name__ == '__main__':
    print(json.dumps(audit(sys.argv[1], sys.argv[2]), indent=2))
