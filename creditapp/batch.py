"""Batch scoring: score every customer in an uploaded CSV or Excel file and build the results files."""
import base64
import csv
import io
from collections import Counter

from .engine import NT_DOLLARS, RAW_FIELDS
from .i18n import error as translate_error, localise_result
from .security import csv_safe
from .validation import ALIASES, ValidationError, parse_customer
from .xlsx import XlsxError, read_rows, write_rows

MAX_ROWS = 10_000
ID_COLUMNS = ("id", "customer_id", "customer id")
OUTCOME_COLUMNS = ("default", "default payment next month", "defaulted")


class BatchError(ValueError):
    pass


def _norm(header):
    h = (header or "").strip().lstrip("\ufeff")
    up = h.upper()
    return ALIASES.get(up, up) if up in RAW_FIELDS or up in ALIASES else h


def _cell(row, col):
    """The stripped value of an optional column, or '' if the column or the cell is missing."""
    return row[col].strip() if col is not None and col < len(row) else ""


def score_csv(text, engine, cutoff=None, display=NT_DOLLARS, lang="en"):
    """Score every row of a CSV whose amounts are in `display`'s currency."""
    if not text.strip():
        raise BatchError("The file is empty.")
    try:
        return score_rows(csv.reader(io.StringIO(text)), engine, cutoff, display, lang)
    except csv.Error:
        raise BatchError("The file could not be read as CSV.")


def score_xlsx(data, engine, cutoff=None, display=NT_DOLLARS, lang="en"):
    """Score every row of the first sheet of an Excel (.xlsx) file."""
    try:
        rows = read_rows(data)
    except XlsxError as e:
        raise BatchError(str(e))
    if not any(any(str(c).strip() for c in r) for r in rows):
        raise BatchError("The file is empty.")
    return score_rows(iter(rows), engine, cutoff, display, lang)


def score_rows(reader, engine, cutoff=None, display=NT_DOLLARS, lang="en"):
    """Score rows of text cells: the first row is the header, the rest are customers.
    Reasons and row errors are worded in `lang`; the column names stay in English."""
    try:
        header = [_norm(h) for h in next(reader)]
    except StopIteration:
        raise BatchError("The file is empty.")
    missing = [f for f in RAW_FIELDS if f not in header]
    if missing:
        raise BatchError(f"Missing column{'s' if len(missing) > 1 else ''}: {', '.join(missing)}.")
    id_col = next((i for i, h in enumerate(header) if h.lower() in ID_COLUMNS), None)
    y_col = next((i for i, h in enumerate(header) if h.lower() in OUTCOME_COLUMNS), None)

    results, errors, outcomes = [], [], []
    for n, row in enumerate(reader, start=2):          # row 1 is the header
        if not any(cell.strip() for cell in row):
            continue
        if len(results) + len(errors) >= MAX_ROWS:
            raise BatchError(f"Too many rows: the limit is {MAX_ROWS:,} customers per file.")
        record = dict(zip(header, row))
        try:
            customer = parse_customer(record, to_base=display.to_base(1))
        except ValidationError as e:
            errors.append(translate_error(lang, f"Row {n}: {next(iter(e.errors.values()))}"))
            continue
        r = localise_result(engine.score(customer, cutoff, display), lang)
        cid = _cell(row, id_col) or str(n - 1)
        results.append({"id": cid[:64], **{k: r[k] for k in ("score", "probability_of_default", "decision", "reasons")}})
        y = _cell(row, y_col)
        outcomes.append((r["decision"], int(y)) if y in ("0", "1") else None)
    if not results:
        raise BatchError("No valid customer rows were found." + (f" First problem: {errors[0]}" if errors else ""))
    return {"results": results, "errors": errors, "summary": summarise(results, outcomes),
            "csv": to_csv(results), "xlsx": to_xlsx(results)}


def summarise(results, outcomes):
    n = len(results)
    approved = [r for r in results if r["decision"] == "approve"]
    reasons = Counter(reason.split(":")[0] for r in results if r["decision"] == "decline" for reason in r["reasons"][:1])
    s = {
        "customers": n,
        "approved": len(approved),
        "approval_rate": len(approved) / n,
        "average_score": sum(r["score"] for r in results) / n,
        "average_pd": sum(r["probability_of_default"] for r in results) / n,
        "top_reasons": reasons.most_common(5),
    }
    known = [o for o in outcomes if o is not None]
    if len(known) == n:            # the file includes real outcomes: show how the decisions did
        app = [y for d, y in known if d == "approve"]
        dec = [y for d, y in known if d == "decline"]
        s["backtest"] = {
            "default_rate_all": sum(y for _, y in known) / n,
            "default_rate_approved": sum(app) / len(app) if app else None,
            "default_rate_declined": sum(dec) / len(dec) if dec else None,
            "defaulters_stopped": (sum(dec) / max(sum(y for _, y in known), 1)),
        }
    return s


RESULT_COLUMNS = ["id", "score", "probability_of_default", "decision", "reason_1", "reason_2", "reason_3"]


def _reasons(r):
    # reason codes explain a decline, so approved customers get empty reason columns
    return ((r["reasons"] if r["decision"] == "decline" else []) + ["", "", ""])[:3]


def to_csv(results):
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(RESULT_COLUMNS)
    for r in results:
        w.writerow([csv_safe(r["id"]), r["score"], f"{r['probability_of_default']:.4f}", r["decision"],
                    *[csv_safe(x) for x in _reasons(r)]])
    return out.getvalue()


def to_xlsx(results):
    """The same results as an Excel file, base64-encoded for the page to hand to the browser.
    Text goes in as plain strings, which Excel never runs as formulas, so no csv_safe prefix is needed."""
    rows = [RESULT_COLUMNS] + [[r["id"], r["score"], round(r["probability_of_default"], 4), r["decision"], *_reasons(r)]
                               for r in results]
    return base64.b64encode(write_rows(rows, "Results")).decode("ascii")
