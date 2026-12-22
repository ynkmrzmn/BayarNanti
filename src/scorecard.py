"""Points-based credit scorecard on top of WOE binning.

Score = offset + factor * ln(odds of being good), with
    factor = PDO / ln(2)            (every PDO points doubles the odds)
    offset = base_score - factor * ln(base_odds)
so a customer at `base_score` has good:bad odds of `base_odds`.
"""
import math

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

from features import FEATURE_LABELS, FEATURE_UNITS
from woe import MonotonicBinner


# ---------------------------------------------------------------- bin wording
def _plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def _fmt_pct(v):
    if v != 0 and abs(v) < 0.01:
        return f"{v * 100:.2f}%"
    if v != 0 and abs(v) < 0.1:
        return f"{v * 100:.1f}%".replace(".0%", "%")
    return f"{v * 100:.0f}%"


def _fmt_money(v):
    if v < 1000:
        return f"NT${v:,.0f}"
    if v < 10000:
        return f"NT${v / 1000:.1f}k".replace(".0k", "k")
    return f"NT${v / 1000:.0f}k"


def describe_bin(unit, lo, hi, x_min, x_max):
    """Plain-language description of the bin (lo, hi]."""
    if unit in ("status", "months", "count"):
        a = int(math.floor(lo)) + 1 if np.isfinite(lo) else int(x_min)
        b = int(math.floor(hi)) if np.isfinite(hi) else int(x_max)
        if unit == "status":
            if b <= 0:
                return "up to date"
            if a <= 0 and b >= 1:
                return f"up to date or up to {_plural(b, 'month')} late"
            if not np.isfinite(hi):
                return f"{a}+ months late"
            return f"{a} month late" if a == b == 1 else f"{a}-{b} months late"
        suffix = " months" if unit == "months" else ""
        if a == b:
            if unit == "months":
                return "no late payment" if a == 0 else _plural(a, "month")
            return f"{a}{suffix}"
        if not np.isfinite(hi):
            return f"{a} or more{suffix}"
        return f"{a}-{b}{suffix}"
    fmt = _fmt_pct if unit == "pct" else _fmt_money
    if x_min >= 0 and not np.isfinite(lo) and hi <= 0:
        return f"{fmt(0)} (nothing paid)"
    if x_min >= 0 and lo == 0 and np.isfinite(hi):
        return f"above {fmt(0)}, up to {fmt(hi)}"
    if not np.isfinite(lo):
        return f"up to {fmt(hi)}"
    if not np.isfinite(hi):
        return f"above {fmt(lo)}"
    return f"{fmt(lo)} to {fmt(hi)}"


# ---------------------------------------------------------------- scorecard
class Scorecard:
    def __init__(self, pdo=20, base_score=600, base_odds=50, max_bins=6,
                 min_bin_frac=0.05, iv_min=0.02, corr_max=0.7, min_points_spread=3):
        self.pdo, self.base_score, self.base_odds = pdo, base_score, base_odds
        self.max_bins, self.min_bin_frac = max_bins, min_bin_frac
        self.iv_min, self.corr_max = iv_min, corr_max
        self.min_points_spread = min_points_spread
        self.factor = pdo / math.log(2)
        self.offset = base_score - self.factor * math.log(base_odds)

    def fit(self, X, y):
        y = np.asarray(y)
        self.binners_ = {c: MonotonicBinner(self.max_bins, self.min_bin_frac).fit(X[c], y) for c in X.columns}
        self.iv_table_ = (pd.Series({c: b.iv_ for c, b in self.binners_.items()}, name="IV")
                          .sort_values(ascending=False))
        W = self._woe(X, X.columns)

        # keep features with useful IV, dropping any too correlated with a stronger one
        kept, self.dropped_ = [], {}
        for c in self.iv_table_.index:
            if self.iv_table_[c] < self.iv_min:
                self.dropped_[c] = f"IV {self.iv_table_[c]:.3f} below {self.iv_min}"
                continue
            clash = [k for k in kept if abs(np.corrcoef(W[c], W[k])[0, 1]) > self.corr_max]
            if clash:
                self.dropped_[c] = f"correlated with {clash[0]}"
                continue
            kept.append(c)

        # fit, then drop any feature whose coefficient has the wrong sign,
        # or that moves the score by too few points to matter
        while True:
            lr = LogisticRegression(alpha=1e-6, max_iter=2000).fit(W[kept], y)
            coefs = pd.Series(lr.coef_[0], index=kept)
            wrong = coefs[coefs > 0]          # higher WOE (safer) must lower default odds
            if not wrong.empty:
                worst = wrong.idxmax()
                self.dropped_[worst] = "coefficient had the wrong sign"
                kept.remove(worst)
                continue
            spread = pd.Series({c: abs(coefs[c]) * np.ptp(self.binners_[c].woe_) * self.factor for c in kept})
            if spread.min() < self.min_points_spread:
                weakest = spread.idxmin()
                self.dropped_[weakest] = f"moves the score by only {spread.min():.1f} points"
                kept.remove(weakest)
                continue
            break

        self.features_, self.lr_ = kept, lr
        self.coef_ = coefs
        self.table_ = self._points_table()
        return self

    def _woe(self, X, cols):
        return pd.DataFrame({c: self.binners_[c].transform(X[c]) for c in cols}, index=X.index)

    def _points_table(self):
        b0 = self.lr_.intercept_[0]
        n = len(self.features_)
        rows = []
        for c in self.features_:
            b = self.binners_[c]
            beta = self.coef_[c]
            for i, (lo, hi) in enumerate(b.edges()):
                pts = -(beta * b.woe_[i] + b0 / n) * self.factor + self.offset / n
                rows.append({
                    "feature": c,
                    "feature_label": FEATURE_LABELS[c],
                    "bin": i,
                    "lower": lo,
                    "upper": hi,
                    "description": describe_bin(FEATURE_UNITS[c], lo, hi, b.x_min_, b.x_max_),
                    "customers": int(b.n_[i]),
                    "default_rate": b.rate_[i],
                    "woe": b.woe_[i],
                    "points": int(round(pts)),
                })
        return pd.DataFrame(rows)

    # ---------------------------------------------------------- predictions
    def predict_proba(self, X):
        """Probability of default from the fitted model (before rounding points)."""
        return self.lr_.predict_proba(self._woe(X, self.features_))[:, 1]

    def points(self, X):
        """Points per feature for every customer (integer scorecard)."""
        out = {}
        for c in self.features_:
            pts = self.table_.loc[self.table_.feature == c, "points"].to_numpy()
            out[c] = pts[self.binners_[c].bin_index(X[c])]
        return pd.DataFrame(out, index=X.index)

    def score(self, X):
        return self.points(X).sum(axis=1)

    def score_to_pd(self, score):
        odds = np.exp((np.asarray(score, dtype=float) - self.offset) / self.factor)
        return 1 / (1 + odds)

    def reasons(self, X, top=3):
        """Reason codes: the features where a customer lost the most points
        compared with the best possible bin (standard adverse-action method)."""
        P = self.points(X)
        best = self.table_.groupby("feature")["points"].max()
        lost = best[P.columns].to_numpy() - P.to_numpy()
        out = []
        for r, (_, row) in enumerate(X.iterrows()):
            order = np.argsort(-lost[r])
            items = []
            for j in order[:top]:
                if lost[r, j] <= 0:
                    break
                c = P.columns[j]
                bin_i = int(self.binners_[c].bin_index([row[c]])[0])
                desc = self.table_[(self.table_.feature == c) & (self.table_.bin == bin_i)].description.iloc[0]
                items.append(f"{FEATURE_LABELS[c]}: {desc} (-{int(lost[r, j])} pts)")
            out.append(items)
        return out
