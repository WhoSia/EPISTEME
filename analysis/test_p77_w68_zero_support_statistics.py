import tempfile, unittest, zipfile
from pathlib import Path
from p77_w68_zero_support_statistics import calculate, read_sheet_grid, recall_matrix, _col_index

NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'


def _write_xlsx(path, cells_xml, shared=('alpha', 'beta')):
    wb = ('<workbook xmlns="%s" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
          '<sheets><sheet name="s1" sheetId="1" r:id="rId1"/></sheets></workbook>' % NS)
    rels = ('<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>'
            '</Relationships>')
    sst = '<sst xmlns="%s">' % NS + ''.join('<si><t>%s</t></si>' % s for s in shared) + '</sst>'
    sheet = '<worksheet xmlns="%s"><sheetData>%s</sheetData></worksheet>' % (NS, cells_xml)
    with zipfile.ZipFile(path, 'w') as z:
        z.writestr('xl/workbook.xml', wb)
        z.writestr('xl/_rels/workbook.xml.rels', rels)
        z.writestr('xl/sharedStrings.xml', sst)
        z.writestr('xl/worksheets/sheet1.xml', sheet)


class ZeroSupportTests(unittest.TestCase):
    def test_invalid_matrix(self):
        for x in ([[1,2,3]],[[0,.1,.2],[0,.1,2]],[[0,0,0],[0,0,0]]):
            with self.assertRaises(ValueError): calculate(x)
    def test_all_tie_row_not_independent_information(self):
        m=[[0,.1,.8],[.8,0,0],[.2,.1,.5],[.1,0,.9],[0,.2,.6]]
        a,b=calculate(m),calculate(m+[[0,0,0]])
        self.assertEqual(a['df'],[2,8]); self.assertEqual(b['df'],[2,10])
        self.assertAlmostEqual(a['friedman'],b['friedman'])
        for v,w in zip(a['means'],b['means']): self.assertAlmostEqual(v*5/6,w)
    def test_with_original_workbook_values(self):
        m=[[0,0,.435897435897435],[0,0,0],[.0942760942760942,0,.646319569120287],[.8,0,0],[0,.122807017543859,.91578947368421],[0,0,.642276422764227]]
        a,b=calculate(m),calculate(m[:1]+m[2:])
        self.assertAlmostEqual(a['F'],2.740247265706394)
        self.assertAlmostEqual(a['p'],.11248014006749694)
        self.assertAlmostEqual(b['F'],2.9544773098774697)
        self.assertAlmostEqual(b['p'],.10944148751441368)
        self.assertAlmostEqual(a['friedman'],4.588235294117648)
        self.assertAlmostEqual(a['friedman_p'],.10085033961527574)
        self.assertAlmostEqual(a['friedman'],b['friedman'])


class WorkbookReaderTests(unittest.TestCase):
    def test_col_index(self):
        self.assertEqual(_col_index('A1'), 0)
        self.assertEqual(_col_index('C5'), 2)
        self.assertEqual(_col_index('AA10'), 26)
        with self.assertRaises(ValueError): _col_index('12')

    def test_read_shared_numeric_inline(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 't.xlsx'
            _write_xlsx(p, '<row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1"><v>0.5</v></c></row>'
                           '<row r="2"><c r="C2" t="inlineStr"><is><t>x</t></is></c><c r="D2" s="1"/></row>')
            g = read_sheet_grid(p, 's1', 2, 4)
            self.assertEqual(g[0][0], 'alpha')
            self.assertEqual(g[0][1], 0.5)
            self.assertIsNone(g[0][2])
            self.assertEqual(g[1][2], 'x')
            self.assertIsNone(g[1][3])

    def test_missing_sheet_and_broken_zip_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / 't.xlsx'
            _write_xlsx(p, '')
            with self.assertRaises(ValueError): read_sheet_grid(p, 'other', 2, 2)
            bad = Path(d) / 'bad.xlsx'
            bad.write_bytes(p.read_bytes()[:-10])
            with self.assertRaises((ValueError, zipfile.BadZipFile)): read_sheet_grid(bad, 's1', 2, 2)

    def test_recall_matrix_rejects_non_numeric_cell(self):
        grid = [[0.0]*8 for _ in range(28)]
        self.assertEqual(len(recall_matrix(grid)), 6)
        grid[4][2] = '0.0'
        with self.assertRaises(ValueError): recall_matrix(grid)
