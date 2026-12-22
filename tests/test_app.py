import io

import pytest

from conftest import ROOT


@pytest.mark.parametrize("path", ["/", "/strategy", "/example", "/score?example=aina", "/score?example=nobody", "/score", "/score?sample=0", "/score?sample=999", "/score?sample=x",
                                  "/check", "/check?score=538", "/batch", "/model", "/api", "/api/health"])
def test_pages_load(client, path):
    assert client.get(path).status_code == 200


def test_security_headers_on_every_response(client):
    for path in ["/", "/api/health", "/does-not-exist"]:
        h = client.get(path).headers
        assert "script-src 'self'" in h["Content-Security-Policy"]
        assert h["X-Content-Type-Options"] == "nosniff"
        assert h["X-Frame-Options"] == "DENY"


def test_score_form_shows_decision(client, customer):
    r = client.post("/score", data={k: str(v) for k, v in customer.items()})
    assert r.status_code == 200
    assert b"Points for each habit" in r.data


def test_score_form_reports_errors(client, customer):
    customer["LIMIT_BAL"] = "abc"
    r = client.post("/score", data={k: str(v) for k, v in customer.items()})
    assert r.status_code == 400
    assert b"Credit limit must be a number." in r.data


def test_user_input_is_escaped(client, customer):
    customer["LIMIT_BAL"] = '"><script>alert(1)</script>'
    r = client.post("/score", data={k: str(v) for k, v in customer.items()})
    assert b"<script>alert(1)</script>" not in r.data


def test_score_checker(client, engine):
    r = client.get(f"/check?score={engine.cutoff + 10}")
    assert r.status_code == 200
    assert b"Approved" in r.data and b"10 points above the cutoff" in r.data
    r = client.get(f"/check?score={engine.cutoff}")
    assert b"Exactly on the cutoff" in r.data
    r = client.get(f"/check?score={engine.cutoff - 1}")
    assert b"1 point below the cutoff" in r.data


@pytest.mark.parametrize("value,message", [("abc", b"whole number"), ("5.5", b"whole number"),
                                           ("1000", b"Scores on this scorecard run from")])
def test_score_checker_rejects_bad_input(client, value, message):
    r = client.get(f"/check?score={value}")
    assert r.status_code == 200 and message in r.data


def test_check_score_matches_the_full_scoring(engine, customer):
    full = engine.score(customer)
    check = engine.check_score(full["score"])
    assert check["probability_of_default"] == full["probability_of_default"]
    assert check["decision"] == full["decision"]


def test_api_score(client, customer):
    r = client.post("/api/score", json=customer)
    body = r.get_json()
    assert r.status_code == 200
    assert set(body) >= {"score", "probability_of_default", "decision", "cutoff", "reasons", "attributes"}


def test_api_rejects_bad_input(client, customer):
    assert client.post("/api/score", data="not json", content_type="application/json").status_code == 400
    assert client.post("/api/score", json=[customer]).status_code == 400
    customer["PAY_1"] = 12
    r = client.post("/api/score", json=customer)
    assert r.status_code == 400 and "PAY_1" in r.get_json()["fields"]


@pytest.mark.parametrize("cutoff", [True, "500", 299, 801, 5.5])
def test_api_rejects_bad_cutoff(client, customer, cutoff):
    assert client.post("/api/score", json=dict(customer, cutoff=cutoff)).status_code == 400


def test_api_unknown_route_returns_json_404(client):
    r = client.get("/api/nothing")
    assert r.status_code == 404 and r.is_json


def test_batch_upload(client):
    data = (ROOT / "public" / "static" / "sample_customers.csv").read_bytes()
    r = client.post("/batch", data={"file": (io.BytesIO(data), "sample.csv")}, content_type="multipart/form-data")
    assert r.status_code == 200
    assert b"Download all results" in r.data and b"How these decisions would have played out" in r.data


def test_batch_upload_excel(client):
    data = (ROOT / "public" / "static" / "sample_customers.xlsx").read_bytes()
    r = client.post("/batch", data={"file": (io.BytesIO(data), "sample.xlsx")}, content_type="multipart/form-data")
    assert r.status_code == 200
    assert b"Download all results (Excel)" in r.data and b'id="result-xlsx"' in r.data


@pytest.mark.parametrize("filename,content,message", [
    ("notes.txt", b"hello", b"Only .csv and .xlsx files are accepted."),
    ("old.xls", b"hello", b"Excel Workbook (.xlsx)"),
    ("fake.xlsx", b"hello", b"not a valid Excel"),
    ("bad.csv", b"\xff\xfe\x00bad", b"UTF-8"),
    ("cols.csv", b"ID,LIMIT_BAL\n1,5000\n", b"Missing columns"),
])
def test_batch_rejects_bad_files(client, filename, content, message):
    r = client.post("/batch", data={"file": (io.BytesIO(content), filename)}, content_type="multipart/form-data")
    assert r.status_code == 400 and message in r.data


def test_batch_without_file(client):
    r = client.post("/batch", data={}, content_type="multipart/form-data")
    assert r.status_code == 400 and b"Choose a CSV or Excel file" in r.data


def test_upload_size_limit(client):
    big = io.BytesIO(b"x" * (3 * 1024 * 1024))
    r = client.post("/batch", data={"file": (big, "big.csv")}, content_type="multipart/form-data")
    assert r.status_code == 413


def test_guided_example_scores_both_customers(client, engine):
    from creditapp.content import EXAMPLES
    html = client.get("/example").get_data(as_text=True)
    for person in EXAMPLES.values():
        assert f'<div class="big-score num">{engine.score(person["customer"])["score"]}</div>' in html


def test_every_hint_has_a_glossary_entry(client):
    import re
    from app import GLOSSARY
    from conftest import ROOT
    keys = set()
    for page in (ROOT / "templates").glob("*.html"):
        keys |= set(re.findall(r'hint\("([a-z_]+)"\)', page.read_text(encoding="utf-8")))
    assert keys and all(keys <= set(g) for g in GLOSSARY.values())


def test_theme_picker_sets_a_cookie(client):
    r = client.post("/theme", data={"theme": "dark", "next": "/example"})
    assert r.status_code == 303 and r.headers["Location"] == "/example"
    assert "theme=dark" in r.headers["Set-Cookie"]
    client.set_cookie("theme", "dark")
    assert b'data-theme="dark"' in client.get("/").data


def test_unknown_theme_is_ignored(client):
    assert "Set-Cookie" not in client.post("/theme", data={"theme": "neon", "next": "/"}).headers
    client.set_cookie("theme", "neon")
    assert b"data-theme" not in client.get("/").data


@pytest.mark.parametrize("code", ["TWD", "MYR", "USD"])
def test_overview_profits_match_the_strategy_page_starting_settings(client, code):
    """The Overview's profit figures use the Strategy page's starting margin (with the currency's tax),
    worked out here the way dashboard.js does it, so the two pages never disagree."""
    import json
    from app import ENGINE, HOLDOUT, dashboard_data
    from creditapp.currency import Rates, display_for
    display = display_for(code, Rates())
    sim = dashboard_data(display, "en", "simple")
    m = sim["meta"]["apr"] * (1 - sim["currency"]["tax"]) - sim["meta"]["cost"]
    l, rows = sim["meta"]["lgd"], HOLDOUT["rows"]
    profit = lambda ok: sum((-l if y else m) * e for s, y, e in zip(rows["s"], rows["y"], rows["e"]) if ok(s))
    client.set_cookie("currency", code)
    page = client.get("/").data.decode()
    assert display.millions(profit(lambda s: s >= sim["meta"]["cutoff"]), 1) in page
    assert display.millions(-profit(lambda s: True), 1) in page
