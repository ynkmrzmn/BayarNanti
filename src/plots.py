"""Chart helpers: thin marks, recessive grid, direct labels, one consistent palette."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter

BLUE = "#257de0"     # repaid / scorecard
ORANGE = "#f47230"   # defaulted / gradient boosting
GRAY = "#b4b4b4"     # de-emphasised
TEXT = "#191919"
TEXT_2 = "#666666"
GRID = "#e6e6e6"


def style():
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 160, "savefig.bbox": "tight",
        "font.size": 10.5, "axes.titlesize": 13, "axes.titleweight": "bold",
        "axes.titlelocation": "left", "axes.titlepad": 12,
        "axes.edgecolor": GRID, "axes.labelcolor": TEXT_2, "axes.linewidth": 0.8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
        "xtick.color": TEXT_2, "ytick.color": TEXT_2,
        "xtick.major.size": 0, "ytick.major.size": 0,
        "text.color": TEXT, "legend.frameon": False,
    })


def _pct_axis(ax, axis="y"):
    (ax.yaxis if axis == "y" else ax.xaxis).set_major_formatter(PercentFormatter(1.0, decimals=0))


def _save(fig, path):
    if path:
        fig.savefig(path)
    return fig


def default_rate_bars(labels, rates, counts, title, path=None):
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    x = np.arange(len(labels))
    ax.bar(x, rates, width=0.6, color=BLUE, edgecolor="white", linewidth=2)
    for xi, r, n in zip(x, rates, counts):
        ax.text(xi, r + 0.015, f"{r:.0%}", ha="center", va="bottom", fontsize=10.5, color=TEXT)
        ax.text(xi, -0.07, f"n={n:,}", ha="center", va="top", fontsize=8.5, color=TEXT_2, transform=ax.get_xaxis_transform())
    ax.set_xticks(x, labels)
    ax.grid(axis="x", visible=False)
    _pct_axis(ax)
    ax.set_ylim(0, max(rates) * 1.18)
    ax.set_ylabel("Defaulted next month")
    ax.set_title(title)
    return _save(fig, path)


def iv_bars(iv, used, path=None):
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    iv = iv.sort_values()
    colors = [BLUE if f in used else GRAY for f in iv.index]
    ax.barh(iv.index, iv.values, color=colors, height=0.62, edgecolor="white", linewidth=2)
    for i, (f, v) in enumerate(iv.items()):
        ax.text(v + 0.01, i, f"{v:.2f}", va="center", fontsize=9, color=TEXT_2)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("Information Value (higher = separates good and bad customers better)")
    ax.set_title("Which behaviours predict default?")
    ax.legend(handles=[Patch(color=BLUE, label="used in scorecard"), Patch(color=GRAY, label="not used")],
              loc="lower right")
    return _save(fig, path)


def score_distribution(score_good, score_bad, cutoff, path=None):
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    lo, hi = int(min(score_good.min(), score_bad.min())), int(max(score_good.max(), score_bad.max()))
    bins = np.arange(lo - 0.5, hi + 6, 5)
    for s, c, lab in [(score_good, BLUE, "Repaid"), (score_bad, ORANGE, "Defaulted")]:
        h, e = np.histogram(s, bins=bins)
        share = h / h.sum()
        mids = (e[:-1] + e[1:]) / 2
        ax.plot(mids, share, color=c, lw=2)
        k = int(np.argmax(share))
        ax.text(mids[k], share[k] + 0.012, lab, color=TEXT, ha="center", fontsize=10)
    ax.axvline(cutoff, color=TEXT_2, lw=1)
    ax.text(cutoff - 1.5, ax.get_ylim()[1] * 0.95, f"cutoff {cutoff}\n← decline | approve →", ha="center", va="top",
            fontsize=9, color=TEXT_2, bbox=dict(facecolor="white", edgecolor="none", pad=2))
    _pct_axis(ax)
    ax.set_xlabel("Scorecard points")
    ax.set_ylabel("Share of group")
    ax.set_title("Repaid and defaulted customers score differently")
    return _save(fig, path)


def calibration_plot(tables, path=None):
    fig, ax = plt.subplots(figsize=(5.2, 4.6))
    mx = max(t[["predicted_pd", "actual_default"]].max().max() for t in tables.values()) * 1.08
    ax.plot([0, mx], [0, mx], color=GRAY, lw=1)
    ax.text(mx * 0.72, mx * 0.64, "perfect calibration", color=TEXT_2, fontsize=8.5, rotation=40)
    for (name, t), c, mk in zip(tables.items(), [BLUE, ORANGE], ["o", "s"]):
        ax.plot(t.predicted_pd, t.actual_default, color=c, lw=2, marker=mk, ms=6, mec="white", mew=1.5, label=name)
    _pct_axis(ax)
    _pct_axis(ax, "x")
    ax.set_xlim(0, mx)
    ax.set_ylim(0, mx)
    ax.set_xlabel("Predicted default rate (per decile)")
    ax.set_ylabel("Actual default rate")
    ax.set_title("Predicted risk matches reality")
    ax.legend(loc="upper left")
    return _save(fig, path)


def profit_curves(curves, points, growth_rate=None, path=None):
    """curves: {name: df with target_rate, profit}; points: {name: (approval_rate, profit)}"""
    fig, ax = plt.subplots(figsize=(8, 4.4))
    for (name, df), c in zip(curves.items(), [BLUE, ORANGE]):
        ax.plot(df.target_rate, df.profit / 1e6, color=c, lw=2)
        end = df[df.target_rate <= 0.93].iloc[-1]
        ax.text(end.target_rate + 0.01, end.profit / 1e6, name, color=TEXT, fontsize=9.5, va="center")
    for name, (rate, prof) in points.items():
        ax.plot(rate, prof / 1e6, marker="D", ms=8, color=TEXT, mec="white", mew=2, zorder=5)
        below = prof < 0
        ax.annotate(name, (rate, prof / 1e6), xytext=(-8, -12 if below else 10), textcoords="offset points",
                    ha="right", va="top" if below else "baseline", fontsize=9, color=TEXT)
    lo, hi = ax.get_ylim()
    ax.set_ylim(lo - (hi - lo) * 0.08, hi)
    if growth_rate:
        ax.axvspan(0.83, 0.97, color="#f3f3f3", zorder=0, lw=0)
        ax.text(0.855, (hi + lo) / 2 - (hi - lo) * 0.1, "growth zone:\nthe better model\npays off here",
                ha="center", va="center", fontsize=8.5, color=TEXT_2)
    ax.axhline(0, color=TEXT_2, lw=0.8)
    _pct_axis(ax, "x")
    ax.set_xlim(0.3, 1.0)
    ax.set_xlabel("Share of customers approved")
    ax.set_ylabel("Profit on holdout (NT$ million)")
    ax.set_title("Profit by approval rate: a flat top, then a cliff")
    return _save(fig, path)
