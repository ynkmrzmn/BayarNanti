import csv
import json
import sys

import pytest

from conftest import ROOT


def test_holdout_samples_score_as_exported(engine):
    """Light parity check that needs no pandas: the app re-scores the exported customers identically."""
    samples = json.loads((ROOT / "model" / "holdout.json").read_text())["samples"]
    for s in samples:
        assert engine.score(s["customer"])["score"] == s["score"]


def test_matches_notebook_on_every_customer(engine):
    """Full parity check: the pure-Python engine gives exactly the notebook's score for all 24,000 customers."""
    np = pytest.importorskip("numpy")
    pytest.importorskip("pandas")
    pytest.importorskip("sklearn")
    sys.path.insert(0, str(ROOT / "src"))
    from sklearn.model_selection import train_test_split
    from features import build_dataset
    from scorecard import Scorecard

    raw, X, y = build_dataset(ROOT / "data" / "credit_card_default.csv")
    train, _ = train_test_split(np.arange(len(y)), test_size=0.4, stratify=y, random_state=42)
    sc = Scorecard().fit(X.iloc[train], y.iloc[train].to_numpy())

    assert sc.features_ == [f["key"] for f in engine.features], "model/scorecard.json is out of date: rerun the notebook"
    expected = sc.score(X).to_numpy()
    with open(ROOT / "data" / "credit_card_default.csv", newline="") as fh:
        got = [engine.score(row)["score"] for row in csv.DictReader(fh)]
    mismatches = sum(int(a != b) for a, b in zip(got, expected))
    assert mismatches == 0


def test_export_uses_the_same_fields_as_the_engine():
    """src/export.py writes the sample CSV the app reads, so both must agree on the raw columns."""
    pytest.importorskip("numpy")
    pytest.importorskip("pandas")
    pytest.importorskip("sklearn")
    sys.path.insert(0, str(ROOT / "src"))
    from creditapp.engine import RAW_FIELDS
    from export import RAW_FIELDS as EXPORT_FIELDS
    assert list(RAW_FIELDS) == EXPORT_FIELDS


def test_value_on_a_cut_goes_to_the_lower_bin(engine):
    f = engine.features[0]
    cut = f["cuts"][0]
    assert engine.bin_index(f, cut) == 0
    assert engine.bin_index(f, cut + 1e-9) == 1


def test_higher_score_means_lower_default_probability(engine):
    pds = [engine.score_to_pd(s) for s in range(engine.min_score, engine.max_score + 1)]
    assert all(a > b for a, b in zip(pds, pds[1:]))


def test_break_even_cutoff_matches_policy(engine):
    import math
    p = engine.model["policy"]
    assert engine.cutoff == math.ceil(engine.offset + engine.factor * math.log(p["lgd"] / p["margin"]))


def test_reasons_are_the_biggest_point_losses(engine, customer):
    customer.update(PAY_1=3, PAY_2=2)
    r = engine.score(customer)
    assert r["decision"] == "decline"
    assert 1 <= len(r["reasons"]) <= 3
    lost = sorted((a["points_lost"] for a in r["attributes"]), reverse=True)
    top = next(a for a in r["attributes"] if r["reasons"][0].startswith(a["label"]))
    assert top["points_lost"] == lost[0]


def test_points_add_up_to_the_score(engine, customer):
    best = engine.score(customer)
    assert sum(a["points"] for a in best["attributes"]) == best["score"]
    assert all(a["points"] <= a["max_points"] for a in best["attributes"])


def test_cutoff_override(engine, customer):
    r = engine.score(customer)
    assert engine.score(customer, cutoff=r["score"])["decision"] == "approve"
    assert engine.score(customer, cutoff=r["score"] + 1)["decision"] == "decline"
