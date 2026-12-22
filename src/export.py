"""Export the trained scorecard and holdout results to model/, where the Flask app reads them.

The app never imports pandas or scikit-learn: everything it needs to score a customer
(bin edges and points) is in model/scorecard.json.
"""
import json
from datetime import date
from pathlib import Path

import numpy as np

from features import BILL, FEATURE_LABELS, FEATURE_UNITS, PAY, PAYAMT
from strategy import break_even_pd

# the columns the app scores from (tests/test_engine.py checks this matches creditapp/engine.py)
RAW_FIELDS = ["LIMIT_BAL"] + PAY + BILL + PAYAMT


def write_json(obj, path, compact=False):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fmt = {"separators": (",", ":")} if compact else {"indent": 1}
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, default=lambda o: o.item() if hasattr(o, "item") else str(o), **fmt)


def export_model(sc, out_dir, margin, lgd, cutoff):
    features = []
    for f in sc.features_:
        t = sc.table_[sc.table_.feature == f].sort_values("bin")
        features.append({
            "key": f,
            "label": FEATURE_LABELS[f],
            "unit": FEATURE_UNITS[f],
            "cuts": [float(c) for c in sc.binners_[f].cuts_],
            "bins": [{"desc": d, "points": int(p), "default_rate": round(float(r), 4), "customers": int(n)}
                     for d, p, r, n in zip(t.description, t.points, t.default_rate, t.customers)],
        })
    model = {
        "name": "Behavioural credit scorecard",
        "version": date.today().isoformat(),
        "scaling": {"offset": sc.offset, "factor": sc.factor, "pdo": sc.pdo,
                    "base_score": sc.base_score, "base_odds": sc.base_odds},
        "policy": {"cutoff": int(cutoff), "margin": margin, "lgd": lgd,
                   "break_even_pd": break_even_pd(margin, lgd)},
        "features": features,
    }
    write_json(model, Path(out_dir) / "scorecard.json")
    return model


def export_sample_csv(raw_te, path, n=200):
    """The first n holdout customers as a ready-to-upload file for the batch scoring page."""
    sample = raw_te.iloc[:n][RAW_FIELDS + ["default"]].copy()
    for col in sample.columns:                      # whole numbers print without a trailing .0
        if (sample[col] % 1 == 0).all():
            sample[col] = sample[col].astype(int)
    sample.insert(0, "ID", [f"C{i + 1:05d}" for i in raw_te.index[:n]])
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    sample.to_csv(path, index=False)


def export_holdout(raw_te, s_te, pd_gb, y_te, ead_te, rule_te, out_dir):
    """Holdout results for the strategy dashboard, plus a few real customers to try.
    `raw_te` keeps the original row index so customer IDs stay traceable."""
    age = np.digitize(raw_te["AGE"].to_numpy(), [30, 45])          # 0: under 30, 1: 30-44, 2: 45+
    # Nine real customers spread across the score range, with a realistic mix of outcomes
    # (some declined customers who defaulted, one who didn't, and one approved customer who
    # defaulted), so both the reason codes and the model's occasional wrong call are visible.
    order = np.argsort(s_te, kind="stable")
    y_sorted = np.asarray(y_te)[order]
    picks = []
    for q, target in zip((0.02, 0.12, 0.25, 0.38, 0.5, 0.62, 0.75, 0.9, 0.99), (1, 0, 1, 0, 0, 1, 0, 0, 0)):
        pos = int(q * (len(order) - 1))
        near = sorted(np.where(y_sorted == target)[0], key=lambda p: abs(p - pos))
        picks.append(int(order[near[0]]))
    samples = [{"customer": {k: int(raw_te[k].iloc[i]) for k in RAW_FIELDS},
                "score": int(s_te[i]), "defaulted": int(y_te[i])} for i in picks]
    holdout = {
        "n": int(len(y_te)),
        "rows": {
            "s": [int(v) for v in s_te],
            "g": [round(float(v), 4) for v in pd_gb],
            "e": [int(round(float(v))) for v in ead_te],
            "y": [int(v) for v in y_te],
            "r": [int(v) for v in rule_te],
            "sex": [int(v) for v in raw_te["SEX"]],
            "age": [int(v) for v in age],
        },
        "samples": samples,
    }
    write_json(holdout, Path(out_dir) / "holdout.json", compact=True)
    return holdout
