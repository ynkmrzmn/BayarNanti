import csv
import io
from datetime import datetime, timezone

import pytest

from creditapp import currency
from creditapp.batch import score_csv
from creditapp.currency import CURRENCIES, Display, Rates, display_for
from creditapp.engine import RAW_FIELDS
from creditapp.validation import MONEY_FIELDS, ValidationError, parse_customer

MYR = Display(CURRENCIES["MYR"], 0.125)          # NT$8 = RM1, easy to check by hand


def in_myr(customer):
    return {k: (v * MYR.rate if k in MONEY_FIELDS else v) for k, v in customer.items()}


# ---------------------------------------------------------------- formatting
def test_nt_dollar_text_is_left_alone():
    assert Display().text("up to NT$30k") == "up to NT$30k"


@pytest.mark.parametrize("text,expected", [
    ("up to NT$30k", "up to RM3.8k"),
    ("NT$1.5k to NT$3.5k", "RM188 to RM438"),
    ("above NT$140k", "above RM18k"),
    ("NT$0 (nothing paid)", "RM0 (nothing paid)"),
])
def test_bin_text_is_reworded_in_the_chosen_currency(text, expected):
    assert MYR.text(text) == expected


def test_money_formats():
    assert MYR.money(50_000) == "RM6,250"
    assert MYR.money(-800) == "−RM100"
    assert MYR.millions(-10_000_000) == "−RM1.25M"
    assert Display().compact(2_000_000) == "NT$2M"


# ---------------------------------------------------------------- scoring
def test_converted_amounts_score_exactly_the_same(engine, customer):
    base = engine.score(parse_customer(customer))
    local = engine.score(parse_customer(in_myr(customer), to_base=MYR.to_base(1)), display=MYR)
    assert local["score"] == base["score"] and local["decision"] == base["decision"]
    assert local["currency"] == "MYR"


def test_range_errors_are_worded_in_the_entered_currency(customer):
    customer["LIMIT_BAL"] = 2_000_000                # RM2M = NT$16M, above the NT$10M limit
    with pytest.raises(ValidationError) as e:
        parse_customer(customer, to_base=MYR.to_base(1))
    assert e.value.errors["LIMIT_BAL"] == "Credit limit must be between 0.12 and 1,250,000."


def test_batch_file_in_another_currency(engine, customer):
    out = io.StringIO()
    csv.writer(out).writerows([["ID"] + RAW_FIELDS, ["A1"] + [in_myr(customer)[f] for f in RAW_FIELDS]])
    r = score_csv(out.getvalue(), engine, display=MYR)["results"][0]
    assert r["score"] == engine.score(customer)["score"]


# ---------------------------------------------------------------- exchange rates
def test_rates_fall_back_to_built_in_when_the_service_fails(monkeypatch):
    rates = Rates(live=True)
    monkeypatch.setattr(rates, "_fetch", lambda: (_ for _ in ()).throw(OSError("offline")))
    assert rates.get("MYR") == (CURRENCIES["MYR"].fallback_rate, "built-in", None)


def test_live_rates_are_used_and_cached(monkeypatch):
    rates, calls = Rates(live=True), []
    when = datetime(2026, 12, 20, tzinfo=timezone.utc)

    def fetch():
        calls.append(1)
        return {"TWD": 1.0, "MYR": 0.2, "USD": 0.03}, when
    monkeypatch.setattr(rates, "_fetch", fetch)
    assert rates.get("MYR") == (0.2, "live", when)
    assert rates.get("USD") == (0.03, "live", when)
    assert len(calls) == 1                             # the second call used the cache


def test_last_good_rates_survive_a_later_failure(monkeypatch):
    rates = Rates(live=True)
    monkeypatch.setattr(rates, "_fetch", lambda: ({"TWD": 1.0, "MYR": 0.2, "USD": 0.03}, None))
    rates.get("MYR")
    rates._next_check = 0
    monkeypatch.setattr(rates, "_fetch", lambda: (_ for _ in ()).throw(ValueError("bad reply")))
    assert rates.get("MYR")[:2] == (0.2, "live")


def test_unknown_currency_code_falls_back_to_nt_dollars():
    assert display_for("XYZ", Rates(live=False)).code == currency.BASE


# ---------------------------------------------------------------- web app
def test_currency_picker_sets_a_cookie_and_returns_to_the_page(client):
    r = client.post("/currency", data={"currency": "MYR", "next": "/model"})
    assert r.status_code == 303 and r.headers["Location"] == "/model"
    assert "currency=MYR" in r.headers["Set-Cookie"]


@pytest.mark.parametrize("target", ["https://evil.example", "//evil.example", "/\\evil.example"])
def test_currency_picker_never_redirects_off_site(client, target):
    r = client.post("/currency", data={"currency": "USD", "next": target})
    assert r.headers["Location"] == "/"


def test_unknown_currency_is_ignored(client):
    r = client.post("/currency", data={"currency": "XYZ", "next": "/"})
    assert "Set-Cookie" not in r.headers


@pytest.mark.parametrize("path", ["/", "/score", "/batch", "/model", "/api"])
@pytest.mark.parametrize("code", ["MYR", "USD"])
def test_pages_load_in_every_currency(client, path, code):
    client.set_cookie("currency", code)
    r = client.get(path)
    assert r.status_code == 200 and CURRENCIES[code].symbol.encode() in r.data


def test_score_form_in_ringgit(client, customer):
    client.set_cookie("currency", "MYR")
    rate = display_for("MYR", Rates(live=False)).rate
    local = {k: (round(v * rate, 2) if k in MONEY_FIELDS else v) for k, v in customer.items()}
    r = client.post("/score", data={**{k: str(v) for k, v in local.items()}, "currency": "MYR"})
    assert r.status_code == 200 and b"Credit limit (RM)" in r.data


def test_api_accepts_a_currency(client, engine, customer):
    rate = display_for("USD", Rates(live=False)).rate
    local = {k: (v * rate if k in MONEY_FIELDS else v) for k, v in customer.items()}
    body = client.post("/api/score", json=dict(local, currency="USD")).get_json()
    assert body["currency"] == "USD" and body["score"] == engine.score(customer)["score"]


def test_api_rejects_an_unknown_currency(client, customer):
    r = client.post("/api/score", json=dict(customer, currency="EUR"))
    assert r.status_code == 400 and "currency" in r.get_json()["error"]


def test_rates_endpoint(client):
    body = client.get("/api/rates").get_json()
    assert set(body["rates"]) == set(CURRENCIES) and body["rates"]["TWD"]["rate"] == 1.0
