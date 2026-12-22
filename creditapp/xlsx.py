"""Read the first sheet of an Excel (.xlsx) file and write a simple one, with the standard library only.

An .xlsx file is a zip of XML parts. Reading needs only the workbook, its relationships, the shared
strings and the first sheet. Uploads are untrusted, so the reader refuses any part that declares a
DTD (no entity tricks) and stops before unzipping more than MAX_UNZIPPED bytes (no zip bombs).
"""
import io
import math
import posixpath
import re
import zipfile
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

MAX_UNZIPPED = 40 * 1024 * 1024
NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
      "rel": "http://schemas.openxmlformats.org/package/2006/relationships"}
# characters XML 1.0 cannot carry; dropped from text before writing
_BAD_XML = re.compile("[^\u0009\u000a\u000d\u0020-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]")


class XlsxError(ValueError):
    pass


def _part(zf, name):
    try:
        data = zf.read(name)
    except KeyError:
        raise XlsxError("The Excel file is missing a part it needs.")
    if b"<!DOCTYPE" in data[:2048].upper():
        raise XlsxError("The Excel file could not be read.")
    try:
        return ET.fromstring(data)
    except ET.ParseError:
        raise XlsxError("The Excel file could not be read.")


def _first_sheet_path(zf):
    book = _part(zf, "xl/workbook.xml")
    sheet = book.find("m:sheets/m:sheet", NS)
    if sheet is None:
        raise XlsxError("The Excel file has no sheets.")
    rid = sheet.get(f"{{{NS['r']}}}id")
    for rel in _part(zf, "xl/_rels/workbook.xml.rels").findall("rel:Relationship", NS):
        if rel.get("Id") == rid:
            target = rel.get("Target", "")
            return target.lstrip("/") if target.startswith("/") else posixpath.normpath(posixpath.join("xl", target))
    raise XlsxError("The Excel file could not be read.")


def _shared_strings(zf):
    if "xl/sharedStrings.xml" not in zf.namelist():
        return []
    return ["".join(t.text or "" for t in si.iter(f"{{{NS['m']}}}t"))
            for si in _part(zf, "xl/sharedStrings.xml").findall("m:si", NS)]


def _column(ref):
    """'C7' -> 2 (zero-based column index)."""
    n = 0
    for ch in ref:
        if not ch.isalpha():
            break
        n = n * 26 + ord(ch.upper()) - 64
    return n - 1


def _number(text):
    """Excel stores 20000 as '20000' but sometimes as '19999.999999999996'; give whole numbers back as integers."""
    try:
        v = float(text)
    except ValueError:
        return text
    if math.isfinite(v) and abs(v - round(v)) < 1e-9:
        return str(int(round(v)))
    return text


def read_rows(data):
    """The first sheet as a list of rows of strings; empty rows are kept so row numbers match Excel."""
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except (zipfile.BadZipFile, ValueError):
        raise XlsxError("The file is not a valid Excel (.xlsx) file.")
    with zf:
        if sum(i.file_size for i in zf.infolist()) > MAX_UNZIPPED:
            raise XlsxError("The Excel file is too large once unpacked.")
        strings = _shared_strings(zf)
        sheet = _part(zf, _first_sheet_path(zf))
        rows = []
        for row in sheet.iterfind("m:sheetData/m:row", NS):
            n = int(row.get("r", len(rows) + 1))
            while len(rows) < n - 1:
                rows.append([])
            cells = []
            for c in row.findall("m:c", NS):
                kind, v = c.get("t", "n"), c.find("m:v", NS)
                if kind == "s":
                    i = int(v.text) if v is not None and v.text else -1
                    text = strings[i] if 0 <= i < len(strings) else ""
                elif kind == "inlineStr":
                    text = "".join(t.text or "" for t in c.iter(f"{{{NS['m']}}}t"))
                elif v is None or v.text is None:
                    text = ""
                elif kind == "n":
                    text = _number(v.text)
                else:
                    text = v.text
                col = _column(c.get("r", "")) if c.get("r") else len(cells)
                cells.extend([""] * (col - len(cells) + 1))
                cells[col] = text
            rows.append(cells)
        return rows


def _cell_ref(col, row):
    name = ""
    col += 1
    while col:
        col, rem = divmod(col - 1, 26)
        name = chr(65 + rem) + name
    return f"{name}{row}"


def _cell(value, col, row):
    ref = _cell_ref(col, row) + ('" s="1' if row == 1 else "")     # style 1 (bold) for the header row
    if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value):
        return f'<c r="{ref}"><v>{value}</v></c>'
    # text goes in as an inline string, which Excel never evaluates as a formula
    text = escape(_BAD_XML.sub("", str(value)))
    return f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{text}</t></is></c>'


def write_rows(rows, sheet_name="Sheet1"):
    """A minimal .xlsx with one sheet; numbers stay numbers, everything else is text. The first row is bold."""
    body = "".join(
        f'<row r="{r}">'
        + "".join(_cell(v, c, r) for c, v in enumerate(values)) + "</row>"
        for r, values in enumerate(rows, start=1))
    parts = {
        "[Content_Types].xml":
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
            '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
            '</Types>',
        "_rels/.rels":
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<Relationships xmlns="{NS["rel"]}">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
            '</Relationships>',
        "xl/workbook.xml":
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<workbook xmlns="{NS["m"]}" xmlns:r="{NS["r"]}">'
            f'<sheets><sheet name="{escape(sheet_name)}" sheetId="1" r:id="rId1"/></sheets></workbook>',
        "xl/_rels/workbook.xml.rels":
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<Relationships xmlns="{NS["rel"]}">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
            '</Relationships>',
        "xl/styles.xml":
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<styleSheet xmlns="{NS["m"]}">'
            '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
            '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
            '<borders count="1"><border/></borders>'
            '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
            '<cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
            '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>'
            '</styleSheet>',
        "xl/worksheets/sheet1.xml":
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<worksheet xmlns="{NS["m"]}"><sheetData>{body}</sheetData></worksheet>',
    }
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, xml in parts.items():
            zf.writestr(name, xml)
    return out.getvalue()
