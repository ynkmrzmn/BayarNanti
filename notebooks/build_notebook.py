"""Builds credit_strategy.ipynb from the cells below (keeps the notebook diff-friendly).
Run:  python build_notebook.py && jupyter nbconvert --to notebook --execute --inplace credit_strategy.ipynb
"""
import nbformat as nbf

cells = []
md = lambda s: cells.append(nbf.v4.new_markdown_cell(s.strip()))
code = lambda s: cells.append(nbf.v4.new_code_cell(s.strip()))

md(r"""
# Who should keep their credit line next month?

**A credit risk scorecard and lending strategy for a PayLater-style product**

Every month, a consumer lender has to decide which existing customers can keep spending on credit. Approve too many and defaults eat the margin; approve too few and good customers (and revenue) walk away. This notebook builds that decision end to end on 24,000 real credit card customers: a transparent, bank-style scorecard, a gradient-boosting challenger, and a cutoff strategy derived from unit economics rather than from model accuracy alone.

The headline findings are written up in the [README](../README.md). The last cell exports the scorecard to `model/`, where the Flask web app (`app.py`) reads it to score customers, run batch uploads and drive the strategy dashboard.
""")

code(r"""
import sys, json
sys.path.insert(0, "../src")
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import HistGradientBoostingClassifier

from features import build_dataset, DEMOGRAPHICS, FEATURE_LABELS
from scorecard import Scorecard
import strategy as st
import plots

plots.style()
pd.set_option("display.width", 160)
pd.set_option("display.max_colwidth", 60)
FIG = "../reports/figures/"
SEED = 42

# Business assumptions (illustrative, and adjustable on the web app's strategy dashboard)
MARGIN = 0.15   # net revenue earned on a good customer's balance
LGD = 0.60      # share of the balance lost when a customer defaults
""")

md(r"""
## 1. The data

The dataset is the UCI *Default of Credit Card Clients* data (Yeh & Lien, 2009): credit card customers of a Taiwanese bank with six months of history from April to September 2005, and whether they missed their payment in October. This copy is the 24,000-customer version published in the PyCaret datasets repository. Amounts are in New Taiwan dollars (NT$).

The setting maps closely onto a PayLater or card product: we already know each customer's limit, balances, payments and repayment status, and we must decide who keeps access to credit next month. The target, "default", means missing next month's payment.
""")

code(r"""
raw, X, y = build_dataset("../data/credit_card_default.csv")
src = pd.read_csv("../data/credit_card_default.csv")
audit = pd.Series({
    "customers": len(raw),
    "default rate": f"{y.mean():.1%}",
    "missing values": int(src.isna().sum().sum()),
    "exact duplicate rows": int(src.duplicated().sum()),
    "undocumented EDUCATION codes (0, 5, 6)": int(src.EDUCATION.isin([0, 5, 6]).sum()),
    "undocumented MARRIAGE code (0)": int((src.MARRIAGE == 0).sum()),
})
audit.to_frame("value")
""")

md(r"""
The data is clean apart from a few undocumented category codes, which are folded into "other". The 24 exact duplicates are almost all customers with zero balances and zero payments; with no customer ID to tell them apart they are plausibly different people with identical, inactive accounts, so they are kept. Roughly one customer in five defaults, which is far higher than a healthy consumer book and makes the decision problem sharp.

The single most telling variable is last month's repayment status.
""")

code(r"""
status = raw["PAY_1"].map(lambda v: "Paid in full /\nno spending" if v < 0 else "Paid minimum" if v == 0
                          else "1 month late" if v == 1 else "2 months late" if v == 2 else "3+ months late")
order = ["Paid in full /\nno spending", "Paid minimum", "1 month late", "2 months late", "3+ months late"]
g = y.groupby(status).agg(["mean", "size"]).loc[order]
plots.default_rate_bars(order, g["mean"].values, g["size"].values,
                        "Default rate by last month's repayment status", FIG + "01_default_by_status.png");
""")

md(r"""
Customers who were up to date last month default about 13 to 17% of the time; those two months behind default about 70% of the time. Any model has to beat a simple rule built on this one column, so that rule ("decline anyone who is currently late") becomes the baseline policy later on.

## 2. Behavioural features only, no demographics

The data includes sex, education, marital status and age. None of them are used to score anyone. Two reasons: it is the responsible default for credit decisions, and behaviour is what a lender like a PayLater provider actually observes about thin-file customers. Demographics are kept aside and used only to audit outcomes in section 12. Section 7 measures what this choice costs in accuracy (almost nothing).

Each engineered feature can be explained to a customer in one sentence: how late they have paid, how much of their limit they use, how much of each bill they pay off, and how much money actually arrives.
""")

code(r"""
pd.DataFrame({"meaning": FEATURE_LABELS}).join(X.describe().T[["mean", "min", "max"]].round(2))
""")

md(r"""
## 3. Train, validation and test

The data is split 60/20/20, stratified on the target. The scorecard, its binning and the challenger model are fitted on the training set only. The validation set is used to check the cutoff choice. Every number reported as a result comes from the test set, which nothing was tuned on.
""")

code(r"""
idx = np.arange(len(y))
tr, tmp = train_test_split(idx, test_size=0.4, stratify=y, random_state=SEED)
va, te = train_test_split(tmp, test_size=0.5, stratify=y.iloc[tmp], random_state=SEED)
y_tr, y_va, y_te = (y.iloc[i].to_numpy() for i in (tr, va, te))
pd.DataFrame({"customers": [len(tr), len(va), len(te)],
              "default rate": [y_tr.mean(), y_va.mean(), y_te.mean()]},
             index=["train", "validation", "test"]).style.format({"default rate": "{:.1%}"})
""")

md(r"""
## 4. Binning and Information Value

A traditional scorecard groups each feature into a handful of bins and replaces the raw value with its Weight of Evidence (WOE), the log ratio of good to bad customers in that bin. The binning here is written from scratch in `src/woe.py`, with one rule that matters a lot in practice: the default rate must move in one direction across the bins. That guarantees, for example, that paying more of your bill can never cost you points, which is what a customer, a credit committee or a regulator would expect.

Information Value (IV) then ranks how well each feature separates good from bad customers. Features with low IV, features too correlated with a stronger one, features whose coefficient comes out with the wrong sign, and features that move the score by fewer than 3 points are dropped.
""")

code(r"""
sc = Scorecard(pdo=20, base_score=600, base_odds=50).fit(X.iloc[tr], y_tr)
plots.iv_bars(sc.iv_table_.rename(index=FEATURE_LABELS),
              [FEATURE_LABELS[f] for f in sc.features_], FIG + "02_information_value.png")
pd.Series(sc.dropped_, name="why it was dropped").rename(index=FEATURE_LABELS).to_frame()
""")

md(r"""
## 5. The scorecard

The final model is a logistic regression on the WOE values, turned into points with the industry-standard scaling: 600 points means good:bad odds of 50 to 1, and every 20 points doubles the odds. A customer's score is simply the sum of their points, so anyone can recompute it by hand.
""")

code(r"""
card = sc.table_[["feature_label", "description", "customers", "default_rate", "points"]].copy()
card.columns = ["Attribute", "Bin", "Customers (train)", "Default rate", "Points"]
card.style.format({"Default rate": "{:.1%}", "Customers (train)": "{:,}"}).hide(axis="index")
""")

code(r"""
s_tr, s_va, s_te = (sc.score(X.iloc[i]).to_numpy() for i in (tr, va, te))
print(f"Scores on the test set run from {s_te.min()} to {s_te.max()} (median {np.median(s_te):.0f}).")
print("Logistic regression coefficients (on WOE):")
print(sc.coef_.rename(index=FEATURE_LABELS).round(3).to_string())
""")

md(r"""
## 6. Does it hold up on customers it has never seen?

Banks judge scorecards on discrimination (AUC, Gini, KS), calibration (does a predicted 20% default rate really mean 20%?) and stability (does the score distribution shift between samples, measured by the Population Stability Index).
""")

code(r"""
p_sc = {k: sc.predict_proba(X.iloc[i]) for k, i in [("train", tr), ("validation", va), ("test", te)]}
ys = {"train": y_tr, "validation": y_va, "test": y_te}
metrics_sc = pd.DataFrame({k: st.model_metrics(ys[k], p_sc[k]) for k in ys}).T
psi_tt = st.psi(s_tr, s_te)
print(f"PSI train vs test: {psi_tt:.4f}  (below 0.10 is conventionally treated as stable)")
metrics_sc.round(3)
""")

md(r"""
Performance on the test set matches training almost exactly, so the scorecard is not overfitted, and the score distribution is stable.

## 7. A challenger: gradient boosting

A gradient-boosting model (scikit-learn's `HistGradientBoostingClassifier`) gets the engineered features plus all the raw monthly columns, again with no demographics. It can find interactions and non-monotonic patterns the scorecard cannot.
""")

code(r"""
raw_cols = [c for c in raw.columns if c not in DEMOGRAPHICS + ["default"]]
X_gb = pd.concat([X, raw[raw_cols].add_prefix("raw_")], axis=1)

def make_gb():
    return HistGradientBoostingClassifier(learning_rate=0.05, max_iter=400, max_leaf_nodes=15,
                                          min_samples_leaf=50, l2_regularization=1.0,
                                          early_stopping=True, validation_fraction=0.15, random_state=SEED)

gb = make_gb().fit(X_gb.iloc[tr], y_tr)
p_gb = {k: gb.predict_proba(X_gb.iloc[i])[:, 1] for k, i in [("validation", va), ("test", te)]}
comparison = pd.DataFrame({"Scorecard": st.model_metrics(y_te, p_sc["test"]),
                           "Gradient boosting": st.model_metrics(y_te, p_gb["test"])}).T
comparison.round(3)
""")

code(r"""
cal = {"Scorecard": st.calibration_table(y_te, p_sc["test"]),
       "Gradient boosting": st.calibration_table(y_te, p_gb["test"])}
plots.calibration_plot(cal, FIG + "04_calibration.png");
""")

md(r"""
Gradient boosting ranks risk better (higher Gini and KS on the test set) and both models are well calibrated, which matters because the cutoff in the next section is set directly on predicted default rates.

**What does leaving out demographics cost?** Refitting both models with sex, education, marital status and age added gives the comparison below.
""")

code(r"""
X_demo = pd.concat([X, raw[DEMOGRAPHICS]], axis=1)
sc_demo = Scorecard().fit(X_demo.iloc[tr], y_tr)
X_gb_demo = pd.concat([X_gb, raw[DEMOGRAPHICS]], axis=1)
gb_demo = make_gb().fit(X_gb_demo.iloc[tr], y_tr)
fair_cost = pd.DataFrame({
    "Gini without demographics": [comparison.loc["Scorecard", "Gini"], comparison.loc["Gradient boosting", "Gini"]],
    "Gini with demographics": [st.model_metrics(y_te, sc_demo.predict_proba(X_demo.iloc[te]))["Gini"],
                               st.model_metrics(y_te, gb_demo.predict_proba(X_gb_demo.iloc[te])[:, 1])["Gini"]],
}, index=["Scorecard", "Gradient boosting"])
fair_cost["difference"] = fair_cost.iloc[:, 1] - fair_cost.iloc[:, 0]
print("Demographics the scorecard would pick up:", [f for f in sc_demo.features_ if f in DEMOGRAPHICS])
fair_cost.round(4)
""")

md(r"""
## 8. From score to decision: the unit economics

A model only creates value through the decision it drives. Assume a good customer earns the lender a net margin $m$ on their balance and a defaulter costs a loss $L$ on theirs (illustrative defaults: $m$ = 15%, $L$ = 60%). Approving a customer with default probability $PD$ is worth it when the expected gain beats the expected loss:

$$(1 - PD)\cdot m > PD \cdot L \quad\Longleftrightarrow\quad PD < \frac{m}{m + L}$$

With the defaults the break-even default probability is 20%. Because the scorecard is a log-odds scale, that converts straight into a points cutoff: $\text{cutoff} = \text{offset} + \text{factor}\cdot\ln(L/m)$. The cutoff comes from the business, not from the model. As a check, an empirical search for the most profitable cutoff on the validation set should land in the same place.
""")

code(r"""
ead = st.exposure(raw)                 # balance at risk for every customer
be_pd = st.break_even_pd(MARGIN, LGD)
cutoff = st.break_even_cutoff(sc, MARGIN, LGD)

cands = np.arange(s_va.min(), s_va.max() + 1)
val_profit = [st.policy_result(s_va >= c, y_va, ead[va], MARGIN, LGD)["profit"] for c in cands]
val_best = int(cands[int(np.argmax(val_profit))])
print(f"Break-even PD: {be_pd:.1%}  ->  theoretical cutoff: {cutoff} points")
print(f"Most profitable cutoff found by search on the validation set: {val_best} points")
""")

code(r"""
plots.score_distribution(s_te[y_te == 0], s_te[y_te == 1], cutoff, FIG + "03_score_distribution.png");
""")

md(r"""
Now the four candidate policies on the test set: approve everyone, the simple rule (decline anyone currently late), the scorecard at its break-even cutoff, and gradient boosting at the same break-even default probability.
""")

code(r"""
rule_te = X.iloc[te]["pay_status_last"].to_numpy() < 1
policies = {
    "Approve everyone": np.ones(len(te), dtype=bool),
    "Rule: decline anyone currently late": rule_te,
    f"Scorecard (score >= {cutoff})": s_te >= cutoff,
    f"Gradient boosting (PD < {be_pd:.0%})": p_gb["test"] < be_pd,
}
res = pd.DataFrame({k: st.policy_result(a, y_te, ead[te], MARGIN, LGD) for k, a in policies.items()}).T
res["profit (NT$m)"] = res["profit"] / 1e6
res[["approval_rate", "bad_rate", "defaults_caught", "goods_lost", "profit (NT$m)"]].astype(float).style.format(
    {"approval_rate": "{:.1%}", "bad_rate": "{:.1%}", "defaults_caught": "{:.1%}", "goods_lost": "{:.1%}",
     "profit (NT$m)": "{:.2f}"})
""")

md(r"""
Approving everyone loses money: the defaults outweigh the margin. The one-line rule turns that into a healthy profit, and the models do slightly better again. But are those last differences real, or noise from a 4,800-customer test set? A bootstrap (resampling customers 2,000 times) answers that.
""")

code(r"""
keys = list(policies)
boot_rows = {
    "Scorecard vs rule": st.bootstrap_profit_diff(policies[keys[1]], policies[keys[2]], y_te, ead[te], MARGIN, LGD),
    "Gradient boosting vs scorecard": st.bootstrap_profit_diff(policies[keys[2]], policies[keys[3]], y_te, ead[te], MARGIN, LGD),
}
boot = pd.DataFrame(boot_rows).T
for c in ["difference", "ci_low", "ci_high"]:
    boot[c] = boot[c] / 1e6
boot.columns = ["profit difference (NT$m)", "95% CI low", "95% CI high", "P(second policy better)"]
boot.round(2)
""")

code(r"""
# Same approval rate as the rule: who lets in fewer defaulters?
rate_rule = rule_te.mean()
same = {"Rule": rule_te,
        "Scorecard": st.approve_top(s_te, rate_rule),
        "Gradient boosting": st.approve_top(-p_gb["test"], rate_rule)}
pd.DataFrame({k: st.policy_result(a, y_te, ead[te], MARGIN, LGD) for k, a in same.items()}).T[
    ["approval_rate", "bad_rate"]].astype(float).style.format("{:.1%}")
""")

md(r"""
At the profit-maximising cutoff, the three policies are statistically indistinguishable on profit: every confidence interval includes zero. At the same approval rate as the rule, the models do let in noticeably fewer defaulters, but near the optimum the profit curve is so flat that this barely shows up in money. This is a useful, slightly humbling result: **a well-chosen simple rule captures most of the value at a conservative cutoff.**

## 9. Where the better model earns its keep

The picture changes when the business wants growth. Pushing approval rates up means approving customers the rule cannot distinguish, and that is exactly where better risk ranking pays.
""")

code(r"""
curves = {"Scorecard": st.profit_curve(s_te, y_te, ead[te], MARGIN, LGD),
          "Gradient boosting": st.profit_curve(-p_gb["test"], y_te, ead[te], MARGIN, LGD)}
pts = {"Rule": (res.iloc[1].approval_rate, res.iloc[1].profit),
       "Approve everyone": (1.0, res.iloc[0].profit)}
plots.profit_curves(curves, pts, growth_rate=0.9, path=FIG + "05_profit_curves.png");
""")

code(r"""
growth = {}
for rate in [0.80, 0.85, 0.90]:
    a_sc, a_gb = st.approve_top(s_te, rate), st.approve_top(-p_gb["test"], rate)
    b = st.bootstrap_profit_diff(a_sc, a_gb, y_te, ead[te], MARGIN, LGD)
    growth[f"{rate:.0%} approved"] = {
        "scorecard profit (NT$m)": st.policy_result(a_sc, y_te, ead[te], MARGIN, LGD)["profit"] / 1e6,
        "gradient boosting profit (NT$m)": st.policy_result(a_gb, y_te, ead[te], MARGIN, LGD)["profit"] / 1e6,
        "GB advantage (NT$m)": b["difference"] / 1e6,
        "95% CI": f"{b['ci_low']/1e6:.2f} to {b['ci_high']/1e6:.2f}",
        "P(GB better)": b["prob_b_better"],
    }
pd.DataFrame(growth).T
""")

md(r"""
## 10. How sensitive is the cutoff to the assumptions?

Margin and loss rates are business inputs that Finance, Risk and Product will debate. The table shows where the break-even cutoff lands, and what it does to approval rate and profit on the test set, across a range of plausible values.
""")

code(r"""
rows = []
for m in [0.10, 0.15, 0.20]:
    for l in [0.45, 0.60, 0.75]:
        c = st.break_even_cutoff(sc, m, l)
        r = st.policy_result(s_te >= c, y_te, ead[te], m, l)
        rows.append({"margin": f"{m:.0%}", "loss rate": f"{l:.0%}", "cutoff": c,
                     "approval rate": r["approval_rate"], "profit (NT$m)": r["profit"] / 1e6})
sens = pd.DataFrame(rows)
sens.pivot(index="margin", columns="loss rate", values="cutoff").rename_axis(
    index="margin", columns="cutoff by loss rate")
""")

code(r"""
sens.pivot(index="margin", columns="loss rate", values="approval rate").style.format("{:.0%}").set_caption(
    "Approval rate at the break-even cutoff")
""")

md(r"""
## 11. Explaining every decision

A declined customer is entitled to know why, and an operations team needs to know too. Reason codes come straight from the scorecard: the attributes where the customer lost the most points compared with the best possible bin. Here are three declined customers from the test set, chosen just below, around the middle of, and well below the cutoff.
""")

code(r"""
X_te = X.iloc[te].reset_index(drop=True)
declined = np.where(s_te < cutoff)[0]
examples = [declined[np.argmin(np.abs(s_te[declined] - t))] for t in (cutoff - 3, cutoff - 25, s_te.min())]
reasons = sc.reasons(X_te.iloc[examples])
for i, r in zip(examples, reasons):
    print(f"Customer {i}: score {s_te[i]} (cutoff {cutoff}) -> DECLINED; actually defaulted: {'yes' if y_te[i] else 'no'}")
    for line in r:
        print("   -", line)
    print()
""")

md(r"""
## 12. Fairness audit

Demographics were never used to score anyone, but a model can still produce different outcomes across groups through correlated behaviour. The audit compares, at the chosen cutoff, the approval rate, the default rate among approved customers, and the model's ranking power (AUC) within each group. The approval ratio divides each group's approval rate by the highest group's; the common "four-fifths" benchmark flags ratios below 0.8.
""")

code(r"""
from sklearn.metrics import roc_auc_score
demo_te = raw.iloc[te].reset_index(drop=True)
approve = s_te >= cutoff
groups = {
    "Gender": demo_te["SEX"].map({1: "Male", 2: "Female"}),
    "Age band": pd.cut(demo_te["AGE"], [0, 29, 44, 200], labels=["Under 30", "30 to 44", "45 and over"]),
}
rows = []
for dim, g in groups.items():
    for level in g.cat.categories if hasattr(g, "cat") else sorted(g.unique()):
        mask = (g == level).to_numpy()
        rows.append({"dimension": dim, "group": level, "customers": int(mask.sum()),
                     "actual default rate": y_te[mask].mean(),
                     "approval rate": approve[mask].mean(),
                     "default rate if approved": y_te[mask & approve].mean(),
                     "AUC within group": roc_auc_score(y_te[mask], -s_te[mask])})
fair = pd.DataFrame(rows)
fair["approval ratio"] = fair.groupby("dimension")["approval rate"].transform(lambda s: s / s.max())
fair.style.format({"actual default rate": "{:.1%}", "approval rate": "{:.1%}",
                   "default rate if approved": "{:.1%}", "AUC within group": "{:.3f}",
                   "approval ratio": "{:.2f}"}).hide(axis="index")
""")

md(r"""
## 13. Recommendation and monitoring

The recommendation, the numbers behind it and the monitoring plan are written up in the [README](../README.md). The last cell exports the scorecard, the holdout results and the metrics to `model/`. The Flask app reads only those files, so retraining here and rerunning this notebook updates the web app too.
""")

code(r"""
from export import export_model, export_holdout, export_sample_csv, write_json
MODEL_DIR = "../model"
model = export_model(sc, MODEL_DIR, margin=MARGIN, lgd=LGD, cutoff=cutoff)
holdout = export_holdout(raw.iloc[te], s_te, p_gb["test"], y_te, ead[te], rule_te, MODEL_DIR)
export_sample_csv(raw.iloc[te], "../public/static/sample_customers.csv")

results = {
    "test_metrics": comparison.round(4).to_dict(orient="index"),
    "train_val_test_scorecard": metrics_sc.round(4).to_dict(orient="index"),
    "psi_train_test": round(psi_tt, 4),
    "cutoff": cutoff, "validation_best_cutoff": val_best, "break_even_pd": be_pd,
    "policies": res[["approval_rate", "bad_rate", "defaults_caught", "goods_lost", "profit"]].astype(float).round(4).to_dict(orient="index"),
    "bootstrap": boot.round(3).to_dict(orient="index"),
    "growth": pd.DataFrame(growth).T.to_dict(orient="index"),
    "fairness_cost": fair_cost.round(4).to_dict(orient="index"),
    "fairness": fair.round(4).to_dict(orient="records"),
    "same_rate": {k: st.policy_result(a, y_te, ead[te], MARGIN, LGD)["bad_rate"] for k, a in same.items()},
}
write_json(results, MODEL_DIR + "/metrics.json")
sc.table_.to_csv("../outputs/scorecard.csv", index=False)
print(f"Exported {len(model['features'])} attributes, cutoff {model['policy']['cutoff']}, "
      f"{holdout['n']:,} holdout customers to {MODEL_DIR}/")
""")

nb = nbf.v4.new_notebook()
nb["cells"] = cells
nb["metadata"] = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                  "language_info": {"name": "python"}}
nbf.write(nb, "credit_strategy.ipynb")
print("wrote credit_strategy.ipynb with", len(cells), "cells")
