"""Bahasa Melayu: every English string a visitor can see has a Malay entry, and the pages switch."""
import re

import pytest

from conftest import ROOT
from creditapp import i18n
from creditapp.currency import CURRENCIES
from creditapp.lang_ms import MS
from creditapp.validation import MONTH_NAMES, RULES, STATUS_OPTIONS

# t("...") or t('...') in templates; T('...') in dashboard.js
TEMPLATE_KEY = re.compile(r"""\bt\(\s*(?:"([^"]*)"|'([^']*)')""")
JS_KEY = re.compile(r"""\bT\(\s*'((?:[^'\\]|\\.)*)'""")

# messages built in Python that reach the page (validation and upload messages are covered by
# the patterns in i18n.error, tested below)
PY_STRINGS = [
    "Type a whole number, like 538.", "Scores on this scorecard run from {lo} to {hi}.",
    "Page not found", "That page doesn't exist.", "Method not allowed",
    "That address doesn't accept this kind of request.", "File too large", "Uploads are limited to {mb} MB.",
    "Something went wrong", "The server hit an unexpected error. Please try again.",
    "Choose a CSV or Excel file to upload.", "Only .csv and .xlsx files are accepted.",
    "Old .xls files can't be read: in Excel, choose File > Save As > Excel Workbook (.xlsx).",
    "The file must be UTF-8 encoded text (save it from Excel as 'CSV UTF-8', or upload the .xlsx file itself).",
    "The file is empty.", "The file could not be read as CSV.", "No valid customer rows were found.",
    "The file is not a valid Excel (.xlsx) file.", "The Excel file is too large once unpacked.",
    "The Excel file is missing a part it needs.", "The Excel file could not be read.", "The Excel file has no sheets.",
    "Amounts are in New Taiwan dollars (NT$), the currency the model was built in.", "live rate",
    "built-in rate: the live rate service was unavailable",
    "Amounts are shown in {name} at NT$1 = {rate} ({kind}{when}). Scoring always happens in NT$, so the currency never changes a score.",
]


def template_keys():
    keys = set()
    for page in (ROOT / "templates").glob("*.html"):
        for a, b in TEMPLATE_KEY.findall(page.read_text(encoding="utf-8")):
            keys.add(a or b)
    return keys - {""}


def js_keys():
    text = (ROOT / "public" / "static" / "dashboard.js").read_text(encoding="utf-8")
    return {k.replace("\\'", "'") for k in JS_KEY.findall(text)}


def dynamic_keys(engine):
    from app import POLICY_NAMES
    from creditapp.content import EXAMPLES, GLOSSARY
    keys = set(GLOSSARY.values()) | set(POLICY_NAMES) | set(MONTH_NAMES.values())
    keys |= {text for code, text in STATUS_OPTIONS if code <= 0}
    for label, *_ in RULES.values():
        keys |= set(label.split(", "))
    for p in EXAMPLES.values():
        keys |= {p["intro"], *p["habits"], *p.get("advice", [])}
    for c in CURRENCIES.values():
        keys |= {c.name, c.tax_note}
    for f in engine.features:
        keys.add(f["label"])
    return keys


def test_every_page_string_has_malay(engine):
    missing = sorted(k for k in template_keys() | js_keys() | dynamic_keys(engine) | set(PY_STRINGS) if k not in MS)
    assert not missing, "No Malay for:\n" + "\n".join(missing)


def test_dashboard_sends_exactly_the_strings_its_script_uses():
    from app import JS_STRINGS
    assert set(JS_STRINGS) == js_keys()


def test_translations_keep_their_placeholders():
    for en, ms in MS.items():
        assert set(re.findall(r"\{(\w*)\}", en)) == set(re.findall(r"\{(\w*)\}", ms)), en


def test_every_habit_level_is_translated(engine):
    from creditapp.currency import CURRENCIES, Display
    for code in CURRENCIES:
        display = Display(CURRENCIES[code], 1.0, "fallback", None)
        for f in engine.features:
            for b in f["bins"]:
                ms = i18n.phrase("ms", display.text(b["desc"]))
                assert ms != b["desc"] or b["desc"] in MS, b["desc"]
                assert not re.search(r"\b(up to|above|month|late|nothing)\b", ms), ms


@pytest.mark.parametrize("en,ms", [
    ("Credit limit is required.", "Had kredit wajib diisi."),
    ("Bill amount, month 2 must be a number.", "Jumlah bil, bulan 2 mesti nombor."),
    ("Repayment status, month 1 (latest) must be a whole number.", "Status bayaran balik, bulan 1 (terkini) mesti nombor bulat."),
    ("Credit limit must be between 1 and 10,000,000.", "Had kredit mesti antara 1 hingga 10,000,000."),
    ("Row 3: Credit limit must be a number.", "Baris 3: Had kredit mesti nombor."),
    ("Missing columns: PAY_AMT5, PAY_AMT6.", "Lajur tiada dalam fail: PAY_AMT5, PAY_AMT6."),
])
def test_validation_messages_in_malay(en, ms):
    assert i18n.error("ms", en) == ms


def test_scored_customer_in_malay(engine, customer):
    r = i18n.localise_result(engine.score(customer), "ms")
    assert r["score"] == engine.score(customer)["score"]
    words = " ".join([*r["reasons"], *(a["label"] + " " + a["bin"] + " " + a["value_text"] for a in r["attributes"])])
    assert not re.search(r"\b(month|late|up to|above|Credit limit)\b", words), words


@pytest.mark.parametrize("path", ["/", "/example", "/strategy", "/score", "/check?score=538", "/batch", "/model", "/api", "/nope"])
def test_pages_switch_to_malay(client, path):
    client.set_cookie("lang", "ms")
    r = client.get(path)
    assert b'<html lang="ms"' in r.data
    assert "Gambaran keseluruhan".encode() in r.data


def test_language_picker_sets_a_cookie(client):
    r = client.post("/lang", data={"lang": "ms", "next": "/check"})
    assert r.status_code == 303 and r.headers["Location"].endswith("/check")
    assert "lang=ms" in r.headers["Set-Cookie"]
    assert "Set-Cookie" not in client.post("/lang", data={"lang": "fr", "next": "/"}).headers


def test_malay_batch_results(client):
    import io
    client.set_cookie("lang", "ms")
    data = (ROOT / "public" / "static" / "sample_customers.csv").read_bytes()
    r = client.post("/batch", data={"file": (io.BytesIO(data), "sample.csv")}, content_type="multipart/form-data")
    assert r.status_code == 200 and "Muat turun semua keputusan (Excel)".encode() in r.data
    assert b"Repayment status" not in r.data


# ---------------------------------------------------------------- reading level: simple or professional
def test_professional_wording_replaces_real_strings_and_has_malay(engine):
    from creditapp.content import GLOSSARY
    from creditapp.pro import PRO, PRO_GLOSSARY
    page_strings = template_keys() | js_keys() | dynamic_keys(engine) | set(PY_STRINGS)
    assert not sorted(k for k in PRO if k not in page_strings), "PRO keys that no page uses"
    assert set(PRO_GLOSSARY) == set(GLOSSARY)
    pairs = [*PRO.items(), *((GLOSSARY[k], PRO_GLOSSARY[k]) for k in GLOSSARY)]
    for simple, pro in pairs:
        assert set(re.findall(r"\{(\w*)\}", simple)) == set(re.findall(r"\{(\w*)\}", pro)), simple
    missing = sorted(pro for _, pro in pairs if pro not in MS)
    assert not missing, "No Malay for:\n" + "\n".join(missing)


@pytest.mark.parametrize("lang", ["en", "ms"])
@pytest.mark.parametrize("path", ["/", "/example", "/strategy", "/score", "/check?score=538", "/batch", "/model", "/api", "/nope"])
def test_pages_render_in_professional_wording(client, path, lang):
    client.set_cookie("level", "pro")
    client.set_cookie("lang", lang)
    r = client.get(path)
    assert r.status_code in (200, 404)
    assert b'name="level" value="pro" aria-pressed="true"' in r.data


def test_professional_wording_changes_the_words_not_the_numbers(client):
    simple = client.get("/check?score=538").data.decode()
    client.set_cookie("level", "pro")
    pro = client.get("/check?score=538").data.decode()
    assert "Score to PD lookup" in pro and "Score to PD lookup" not in simple
    assert "What does a score mean?" in simple and "What does a score mean?" not in pro
    pct = re.findall(r'<b class="num">([\d.]+%)</b>', simple)
    assert pct and pct == re.findall(r'<b class="num">([\d.]+%)</b>', pro)


def test_professional_dashboard_sends_professional_chart_labels(client):
    client.set_cookie("level", "pro")
    assert b'"Your pass mark": "Your cutoff"' in client.get("/strategy").data


def test_level_picker_sets_a_cookie(client):
    r = client.post("/level", data={"level": "pro", "next": "/model"})
    assert r.status_code == 303 and r.headers["Location"].endswith("/model")
    assert "level=pro" in r.headers["Set-Cookie"]
    assert "Set-Cookie" not in client.post("/level", data={"level": "expert", "next": "/"}).headers
