"""Model metrics and the business layer: turning scores into a credit policy."""
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score, roc_curve, brier_score_loss


# ------------------------------------------------------------------ metrics
def ks_stat(y, p):
    fpr, tpr, _ = roc_curve(y, p)
    return float(np.max(tpr - fpr))


def model_metrics(y, p):
    auc = roc_auc_score(y, p)
    return {"AUC": auc, "Gini": 2 * auc - 1, "KS": ks_stat(y, p), "Brier": brier_score_loss(y, p)}


def calibration_table(y, p, n_bins=10):
    df = pd.DataFrame({"y": np.asarray(y), "p": np.asarray(p)})
    df["band"] = pd.qcut(df["p"].rank(method="first"), n_bins, labels=False) + 1
    return df.groupby("band").agg(customers=("y", "size"), predicted_pd=("p", "mean"), actual_default=("y", "mean"))


def psi(expected, actual, n_bins=10):
    """Population Stability Index between two score distributions."""
    edges = np.unique(np.quantile(expected, np.linspace(0, 1, n_bins + 1)))
    edges[0], edges[-1] = -np.inf, np.inf
    e = np.histogram(expected, edges)[0] / len(expected)
    a = np.histogram(actual, edges)[0] / len(actual)
    e, a = np.clip(e, 1e-6, None), np.clip(a, 1e-6, None)
    return float(np.sum((a - e) * np.log(a / e)))


# ------------------------------------------------------------------ economics
def exposure(raw):
    """Balance at risk: the outstanding statement balance (negative balances = 0)."""
    return np.clip(raw["BILL_AMT1"].to_numpy(dtype=float), 0, None)


def policy_result(approve, y, ead, margin, lgd):
    """Outcome of approving the customers in `approve` (boolean array).

    A good customer earns `margin` x balance over the year (interest and fees net of
    funding and servicing cost). A defaulter loses `lgd` x balance.
    """
    approve = np.asarray(approve, dtype=bool)
    y = np.asarray(y)
    n_app = approve.sum()
    revenue = margin * ead[approve & (y == 0)].sum()
    loss = lgd * ead[approve & (y == 1)].sum()
    return {
        "approval_rate": n_app / len(y),
        "bad_rate": y[approve].mean() if n_app else np.nan,
        "defaults_caught": ((~approve) & (y == 1)).sum() / max((y == 1).sum(), 1),
        "goods_lost": ((~approve) & (y == 0)).sum() / max((y == 0).sum(), 1),
        "revenue": revenue,
        "loss": loss,
        "profit": revenue - loss,
    }


def profit_curve(safety, y, ead, margin, lgd, n_points=101):
    """Approve the safest q% of customers for q from 0 to 100%.

    `safety` is any score where higher means safer (scorecard points, or -PD).
    """
    rows = [policy_result(approve_top(safety, q), y, ead, margin, lgd) | {"target_rate": q}
            for q in np.linspace(0, 1, n_points)]
    return pd.DataFrame(rows)


def break_even_pd(margin, lgd):
    """Approve when expected revenue exceeds expected loss: (1-PD)*m > PD*LGD."""
    return margin / (margin + lgd)


def break_even_cutoff(sc, margin, lgd):
    """The break-even PD as a points cutoff: offset + factor * ln(LGD / m), rounded up."""
    return int(np.ceil(sc.offset + sc.factor * np.log(lgd / margin)))


def bootstrap_profit_diff(approve_a, approve_b, y, ead, margin, lgd, n_boot=2000, seed=0):
    """Bootstrap the profit difference (B minus A) by resampling customers."""
    y = np.asarray(y)
    unit = np.where(y == 0, margin * ead, -lgd * ead)
    da = np.where(np.asarray(approve_a), unit, 0.0)
    db = np.where(np.asarray(approve_b), unit, 0.0)
    diff = db - da
    rng = np.random.default_rng(seed)
    n = len(y)
    boots = np.array([diff[rng.integers(0, n, n)].sum() for _ in range(n_boot)])
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"difference": float(diff.sum()), "ci_low": float(lo), "ci_high": float(hi),
            "prob_b_better": float((boots > 0).mean())}


def approve_top(safety, rate):
    """Approve the safest `rate` share of customers."""
    order = np.argsort(-np.asarray(safety), kind="stable")
    k = int(round(rate * len(order)))
    approve = np.zeros(len(order), dtype=bool)
    approve[order[:k]] = True
    return approve


def swap_set(approve_a, approve_b, y):
    """Who changes decision when moving from policy A to policy B."""
    approve_a, approve_b, y = map(np.asarray, (approve_a, approve_b, y))
    cells = {
        "approved by both": approve_a & approve_b,
        "swap-in (B approves, A declined)": ~approve_a & approve_b,
        "swap-out (A approved, B declines)": approve_a & ~approve_b,
        "declined by both": ~approve_a & ~approve_b,
    }
    return pd.DataFrame({k: {"customers": int(m.sum()), "default_rate": y[m].mean() if m.any() else np.nan}
                         for k, m in cells.items()}).T
