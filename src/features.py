"""Data cleaning and behavioural feature engineering.

The source data has six months of history per customer (April to September 2005).
Suffix 1 is the most recent month (September) and suffix 6 the oldest (April).

PAY_k   repayment status: -2 no spending, -1 paid in full, 0 revolving (minimum paid),
        1..8 number of months the payment is late
BILL_k  statement balance for month k
PAYAMT_k amount paid in month k (mostly settling the previous month's bill)
"""
import numpy as np
import pandas as pd

PAY = [f"PAY_{k}" for k in range(1, 7)]
BILL = [f"BILL_AMT{k}" for k in range(1, 7)]
PAYAMT = [f"PAY_AMT{k}" for k in range(1, 7)]

# Demographic columns: never used to score anyone, only to audit outcomes.
DEMOGRAPHICS = ["SEX", "EDUCATION", "MARRIAGE", "AGE"]
TARGET = "default"


def load_raw(path):
    return pd.read_csv(path)


def clean(df):
    """Fix the undocumented category codes in the source data."""
    df = df.copy()
    # EDUCATION 0, 5, 6 are undocumented; fold them into 4 ("other").
    df["EDUCATION"] = df["EDUCATION"].replace({0: 4, 5: 4, 6: 4})
    # MARRIAGE 0 is undocumented; fold into 3 ("other").
    df["MARRIAGE"] = df["MARRIAGE"].replace({0: 3})
    return df


def _safe_ratio(num, den, fill, lo, hi):
    out = np.where(den > 0, num / np.where(den > 0, den, 1), fill)
    return np.clip(out, lo, hi)


def engineer(df):
    """Build interpretable behavioural features. Every feature here can be
    explained to a customer or a regulator in one sentence."""
    f = pd.DataFrame(index=df.index)
    pay = df[PAY].to_numpy()
    bill = df[BILL].to_numpy(dtype=float)
    payamt = df[PAYAMT].to_numpy(dtype=float)
    limit = df["LIMIT_BAL"].to_numpy(dtype=float)

    # Repayment behaviour
    f["pay_status_last"] = df["PAY_1"].clip(lower=-1)          # -2 and -1 both mean "nothing overdue"
    f["pay_status_prev"] = df["PAY_2"].clip(lower=-1)
    f["max_delay_6m"] = np.clip(pay, 0, None).max(axis=1)
    f["months_late_6m"] = (pay >= 1).sum(axis=1)
    f["months_paid_full_6m"] = (pay == -1).sum(axis=1)

    # How much of the credit line is in use
    f["utilisation_last"] = np.clip(bill[:, 0] / limit, -0.5, 1.5)
    f["utilisation_avg_6m"] = np.clip(bill.mean(axis=1) / limit, -0.5, 1.5)
    f["balance_growth_6m"] = np.clip((bill[:, 0] - bill[:, 5]) / limit, -1.5, 1.5)

    # How much of each bill gets paid (payment in month k settles the bill of month k+1)
    f["pay_to_bill_last"] = _safe_ratio(payamt[:, 0], bill[:, 1], 1.0, 0, 1.5)
    f["pay_to_bill_avg_5m"] = _safe_ratio(payamt[:, :5].sum(axis=1), np.clip(bill[:, 1:], 0, None).sum(axis=1), 1.0, 0, 1.5)

    # How much money actually comes in
    f["paid_last_amount"] = payamt[:, 0]
    f["paid_last_to_limit"] = np.clip(payamt[:, 0] / limit, 0, 1)
    f["paid_avg_to_limit"] = np.clip(payamt.mean(axis=1) / limit, 0, 1)

    # Size of the credit line (the lender's earlier view of the customer)
    f["credit_limit"] = limit
    return f


FEATURE_LABELS = {
    "pay_status_last": "Repayment status last month",
    "pay_status_prev": "Repayment status the month before",
    "max_delay_6m": "Worst payment delay in 6 months",
    "months_late_6m": "Months paid late (of 6)",
    "months_paid_full_6m": "Months paid in full (of 6)",
    "utilisation_last": "Credit utilisation last month",
    "utilisation_avg_6m": "Average utilisation over 6 months",
    "balance_growth_6m": "Balance growth over 6 months (share of limit)",
    "pay_to_bill_last": "Share of last bill paid",
    "pay_to_bill_avg_5m": "Average share of bills paid",
    "paid_last_amount": "Amount paid last month",
    "paid_last_to_limit": "Last payment as share of limit",
    "paid_avg_to_limit": "Average monthly payment as share of limit",
    "credit_limit": "Credit limit",
}

# How to print a value of each feature in plain language
FEATURE_UNITS = {
    "pay_status_last": "status",
    "pay_status_prev": "status",
    "max_delay_6m": "months",
    "months_late_6m": "count",
    "months_paid_full_6m": "count",
    "utilisation_last": "pct",
    "utilisation_avg_6m": "pct",
    "balance_growth_6m": "pct",
    "pay_to_bill_last": "pct",
    "pay_to_bill_avg_5m": "pct",
    "paid_last_amount": "money",
    "paid_last_to_limit": "pct",
    "paid_avg_to_limit": "pct",
    "credit_limit": "money",
}


def build_dataset(path):
    raw = clean(load_raw(path))
    X = engineer(raw)
    return raw, X, raw[TARGET].astype(int)
