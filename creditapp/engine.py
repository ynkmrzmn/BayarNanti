"""Pure-Python scoring engine.

Reads model/scorecard.json (written by the notebook) and scores a customer from their raw
six-month history. No pandas, numpy or scikit-learn is needed at runtime, which keeps the
Vercel function small and fast. tests/test_engine.py checks that every score matches the
notebook's scorecard exactly.
"""
import json
import math
from bisect import bisect_left
from pathlib import Path

from .currency import Display

MONTHS = range(1, 7)
RAW_FIELDS = (["LIMIT_BAL"] + [f"PAY_{k}" for k in MONTHS]
              + [f"BILL_AMT{k}" for k in MONTHS] + [f"PAY_AMT{k}" for k in MONTHS])


def _clip(v, lo, hi):
    return max(lo, min(hi, v))


def _ratio(num, den, fill, lo, hi):
    return _clip(num / den if den > 0 else fill, lo, hi)


def engineer(c):
    """Behavioural features from one customer's raw fields (mirrors src/features.py)."""
    pay = [int(c[f"PAY_{k}"]) for k in MONTHS]
    bill = [float(c[f"BILL_AMT{k}"]) for k in MONTHS]
    paid = [float(c[f"PAY_AMT{k}"]) for k in MONTHS]
    limit = float(c["LIMIT_BAL"])
    return {
        "pay_status_last": max(pay[0], -1),
        "pay_status_prev": max(pay[1], -1),
        "max_delay_6m": max(max(p, 0) for p in pay),
        "months_late_6m": sum(p >= 1 for p in pay),
        "months_paid_full_6m": sum(p == -1 for p in pay),
        "utilisation_last": _clip(bill[0] / limit, -0.5, 1.5),
        "utilisation_avg_6m": _clip(sum(bill) / 6 / limit, -0.5, 1.5),
        "balance_growth_6m": _clip((bill[0] - bill[5]) / limit, -1.5, 1.5),
        "pay_to_bill_last": _ratio(paid[0], bill[1], 1.0, 0, 1.5),
        "pay_to_bill_avg_5m": _ratio(sum(paid[:5]), sum(max(b, 0.0) for b in bill[1:]), 1.0, 0, 1.5),
        "paid_last_amount": paid[0],
        "paid_last_to_limit": _clip(paid[0] / limit, 0, 1),
        "paid_avg_to_limit": _clip(sum(paid) / 6 / limit, 0, 1),
        "credit_limit": limit,
    }


def plural(n, word):
    """'1 month', '3 months'."""
    return f"{n} {word}{'' if n == 1 else 's'}"


NT_DOLLARS = Display()


def format_value(unit, v, display=NT_DOLLARS):
    if unit == "pct":
        return f"{v * 100:.1f}%"
    if unit == "money":
        return display.money(v)
    if unit == "status":
        return "up to date" if v <= 0 else f"{plural(int(v), 'month')} late"
    if unit == "months":
        return "none" if v == 0 else plural(int(v), "month")
    return f"{v:g}"


class ScorecardEngine:
    def __init__(self, model):
        self.model = model
        self.features = model["features"]
        self.offset = model["scaling"]["offset"]
        self.factor = model["scaling"]["factor"]
        self.cutoff = model["policy"]["cutoff"]
        self.best = {f["key"]: max(b["points"] for b in f["bins"]) for f in self.features}
        self.min_score = sum(min(b["points"] for b in f["bins"]) for f in self.features)
        self.max_score = sum(self.best.values())

    @classmethod
    def load(cls, path):
        with open(Path(path), encoding="utf-8") as fh:
            return cls(json.load(fh))

    @staticmethod
    def bin_index(feature, value):
        # bin i covers (cuts[i-1], cuts[i]], the same convention as np.digitize(right=True)
        return bisect_left(feature["cuts"], value)

    def score_to_pd(self, score):
        return 1 / (1 + math.exp((score - self.offset) / self.factor))

    def check_score(self, score, cutoff=None):
        """What a score means on its own: chance of default, decision and distance from the cutoff."""
        cutoff = self.cutoff if cutoff is None else cutoff
        return {"score": score, "probability_of_default": round(self.score_to_pd(score), 4),
                "decision": "approve" if score >= cutoff else "decline",
                "points_from_cutoff": score - cutoff}

    def score(self, customer, cutoff=None, display=NT_DOLLARS):
        """Score a customer whose amounts are in NT$; `display` only changes how money is worded."""
        cutoff = self.cutoff if cutoff is None else cutoff
        x = engineer(customer)
        attributes, total = [], 0
        for f in self.features:
            i = self.bin_index(f, x[f["key"]])
            b = f["bins"][i]
            total += b["points"]
            attributes.append({
                "feature": f["key"], "label": f["label"],
                "value": x[f["key"]], "value_text": format_value(f["unit"], x[f["key"]], display),
                "bin": display.text(b["desc"]), "points": b["points"], "max_points": self.best[f["key"]],
                "points_lost": self.best[f["key"]] - b["points"],
            })
        ranked = sorted((a for a in attributes if a["points_lost"] > 0), key=lambda a: -a["points_lost"])
        return {
            "score": total,
            "probability_of_default": round(self.score_to_pd(total), 4),
            "decision": "approve" if total >= cutoff else "decline",
            "cutoff": cutoff,
            "currency": display.code,
            "reasons": [f"{a['label']}: {a['bin']}" for a in ranked[:3]],
            "attributes": attributes,
        }
