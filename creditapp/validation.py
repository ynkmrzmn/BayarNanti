"""Strict input validation for customer records (form, JSON API and CSV rows).

Everything from a user is treated as untrusted: values are parsed explicitly, checked
against ranges, and rejected with a plain-language message rather than guessed at.
"""
import math

from .engine import MONTHS, plural

MONTH_NAMES = {1: "month 1 (latest)", 2: "month 2", 3: "month 3", 4: "month 4", 5: "month 5", 6: "month 6 (oldest)"}

# field -> (label, kind, minimum, maximum)
RULES = {"LIMIT_BAL": ("Credit limit", "number", 1, 10_000_000)}
for k in MONTHS:
    RULES[f"PAY_{k}"] = (f"Repayment status, {MONTH_NAMES[k]}", "integer", -2, 8)
for k in MONTHS:
    RULES[f"BILL_AMT{k}"] = (f"Bill amount, {MONTH_NAMES[k]}", "number", -10_000_000, 10_000_000)
for k in MONTHS:
    RULES[f"PAY_AMT{k}"] = (f"Amount paid, {MONTH_NAMES[k]}", "number", 0, 10_000_000)

# Every "number" field is an amount of money; its range above is in NT$.
MONEY_FIELDS = frozenset(f for f, (_, kind, _, _) in RULES.items() if kind == "number")

# The original UCI file calls the latest repayment status PAY_0.
ALIASES = {"PAY_0": "PAY_1"}

STATUS_OPTIONS = [(-2, "No spending"), (-1, "Paid in full"), (0, "Paid the minimum")] + \
                 [(m, f"{plural(m, 'month')} late") for m in range(1, 9)]


class ValidationError(ValueError):
    def __init__(self, errors):
        super().__init__("; ".join(errors.values()))
        self.errors = errors


def _parse(raw, kind):
    if isinstance(raw, bool) or raw is None:
        raise ValueError
    if isinstance(raw, (int, float)):
        v = float(raw)
    else:
        text = str(raw).strip().replace(",", "").replace(" ", "")
        if not text or len(text) > 20:
            raise ValueError
        v = float(text)
    if not math.isfinite(v):
        raise ValueError
    if kind == "integer":
        if v != int(v):
            raise ValueError
        return int(v)
    return v


def _amount(v):
    """A range bound for an error message: 10,000,000 or 0.13."""
    return f"{v:,.2f}".rstrip("0").rstrip(".")


def parse_customer(data, to_base=1.0):
    """Return a clean customer dict in NT$, or raise ValidationError with one message per bad field.

    `to_base` converts the money fields from the currency they were entered in to NT$
    (1.0 when they are already in NT$); range messages are worded in the entered currency.
    """
    data = {ALIASES.get(k, k): v for k, v in dict(data).items()}
    clean, errors = {}, {}
    for field, (label, kind, lo, hi) in RULES.items():
        if field not in data or data[field] in ("", None):
            errors[field] = f"{label} is required."
            continue
        try:
            v = _parse(data[field], kind)
        except (ValueError, TypeError):
            what = "a whole number" if kind == "integer" else "a number"
            errors[field] = f"{label} must be {what}."
            continue
        if field in MONEY_FIELDS:
            v *= to_base
            bounds = _amount(lo / to_base), _amount(hi / to_base)
        else:
            bounds = f"{lo:,}", f"{hi:,}"
        if not lo <= v <= hi:
            errors[field] = f"{label} must be between {bounds[0]} and {bounds[1]}."
            continue
        clean[field] = v
    if errors:
        raise ValidationError(errors)
    return clean
