import base64
import io
import zipfile

import pytest

from conftest import ROOT
from creditapp import xlsx
from creditapp.batch import BatchError, score_csv, score_xlsx
from creditapp.xlsx import XlsxError, read_rows, write_rows

SHEET_NS = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'


def excel_style_file(sheet_xml, shared=None, doctype=""):
    """An .xlsx laid out the way Excel saves it: shared strings and a sheet under a relative path."""
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as zf:
        zf.writestr("xl/workbook.xml",
                    f'<workbook {SHEET_NS} xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
                    '<sheets><sheet name="Data" sheetId="1" r:id="rId7"/></sheets></workbook>')
        zf.writestr("xl/_rels/workbook.xml.rels",
                    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                    '<Relationship Id="rId7" Target="worksheets/data.xml"/></Relationships>')
        if shared is not None:
            zf.writestr("xl/sharedStrings.xml",
                        f'<sst {SHEET_NS}>' + "".join(f"<si><t>{s}</t></si>" for s in shared) + "</sst>")
        zf.writestr("xl/worksheets/data.xml", f'{doctype}<worksheet {SHEET_NS}><sheetData>{sheet_xml}</sheetData></worksheet>')
    return out.getvalue()


def test_round_trip_keeps_numbers_text_and_gaps():
    rows = [["ID", "LIMIT_BAL"], ["A1", 20000], [], ["<b>&", -1.5]]
    assert read_rows(write_rows(rows)) == [["ID", "LIMIT_BAL"], ["A1", "20000"], [], ["<b>&", "-1.5"]]


def test_reads_shared_strings_sparse_cells_and_float_noise():
    sheet = ('<row r="1"><c r="A1" t="s"><v>0</v></c><c r="C1" t="s"><v>1</v></c></row>'
             '<row r="3"><c r="A3"><v>19999.999999999996</v></c><c r="C3" t="inlineStr"><is><t>x</t></is></c></row>')
    assert read_rows(excel_style_file(sheet, ["ID", "Name"])) == [["ID", "", "Name"], [], ["20000", "", "x"]]


def test_excel_sample_scores_like_the_csv_sample(engine):
    a = score_xlsx((ROOT / "public" / "static" / "sample_customers.xlsx").read_bytes(), engine)
    b = score_csv((ROOT / "public" / "static" / "sample_customers.csv").read_text(), engine)
    assert a["results"] == b["results"] and a["summary"] == b["summary"]


def test_results_workbook_opens_and_keeps_formulas_as_text(engine, customer):
    from test_batch import make_csv, row
    out = score_csv(make_csv([row(customer, '=HYPERLINK("http://evil.example","x")')]), engine)
    data = base64.b64decode(out["xlsx"])
    rows = read_rows(data)
    assert rows[0][:4] == ["id", "score", "probability_of_default", "decision"]
    assert rows[1][0] == '=HYPERLINK("http://evil.example","x")'
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        assert "<f>" not in zf.read("xl/worksheets/sheet1.xml").decode()


def test_control_characters_are_dropped_from_text():
    assert read_rows(write_rows([["a\x00b\x1fc"]])) == [["abc"]]


@pytest.mark.parametrize("data,message", [
    (b"not a zip", "not a valid Excel"),
    (excel_style_file("", doctype='<!DOCTYPE x [<!ENTITY a "aaaa">]>'), "could not be read"),
])
def test_bad_workbooks_are_refused(data, message):
    with pytest.raises(XlsxError, match=message):
        read_rows(data)


def test_zip_bombs_are_refused(monkeypatch):
    monkeypatch.setattr(xlsx, "MAX_UNZIPPED", 100)
    with pytest.raises(XlsxError, match="too large"):
        read_rows(write_rows([["x" * 500]]))


def test_empty_workbook(engine):
    with pytest.raises(BatchError, match="empty"):
        score_xlsx(write_rows([]), engine)
