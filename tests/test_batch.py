import csv
import io

import pytest

from conftest import ROOT
from creditapp import batch
from creditapp.batch import BatchError, score_csv
from creditapp.engine import RAW_FIELDS


def make_csv(rows, header=None):
    header = header or ["ID"] + RAW_FIELDS
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(header)
    w.writerows(rows)
    return out.getvalue()


def row(customer, cid="A1"):
    return [cid] + [customer[f] for f in RAW_FIELDS]


def test_sample_file_scores_every_row_with_a_backtest(engine):
    text = (ROOT / "public" / "static" / "sample_customers.csv").read_text()
    out = score_csv(text, engine)
    assert out["summary"]["customers"] == 200 and not out["errors"]
    assert "backtest" in out["summary"]
    lines = out["csv"].strip().splitlines()
    assert lines[0] == "id,score,probability_of_default,decision,reason_1,reason_2,reason_3"
    assert len(lines) == 201


def test_missing_columns_are_named(engine):
    with pytest.raises(BatchError, match="Missing columns: PAY_AMT5, PAY_AMT6"):
        score_csv(make_csv([], header=["ID"] + RAW_FIELDS[:-2]), engine)


def test_empty_file(engine):
    with pytest.raises(BatchError, match="empty"):
        score_csv("   ", engine)


def test_bad_rows_are_skipped_with_their_row_number(engine, customer):
    bad = dict(customer, LIMIT_BAL="lots")
    out = score_csv(make_csv([row(customer), row(bad, "A2"), row(customer, "A3")]), engine)
    assert out["summary"]["customers"] == 2
    assert out["errors"] == ["Row 3: Credit limit must be a number."]


def test_lowercase_headers_and_pay_0_are_accepted(engine, customer):
    header = ["id"] + [("pay_0" if f == "PAY_1" else f.lower()) for f in RAW_FIELDS]
    out = score_csv(make_csv([row(customer)], header=header), engine)
    assert out["summary"]["customers"] == 1


def test_formula_injection_is_neutralised(engine, customer):
    out = score_csv(make_csv([row(customer, '=HYPERLINK("http://evil.example","x")')]), engine)
    first_cell = out["csv"].splitlines()[1]
    assert first_cell.startswith("\"'=HYPERLINK") or first_cell.startswith("'=HYPERLINK")


def test_row_limit(engine, customer, monkeypatch):
    monkeypatch.setattr(batch, "MAX_ROWS", 3)
    with pytest.raises(BatchError, match="Too many rows"):
        score_csv(make_csv([row(customer, f"A{i}") for i in range(5)]), engine)
