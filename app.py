"""BayarNanti credit line decisions: Flask web app.

Run locally:   flask --app app run --debug        (or press F5 in VS Code)
Deploy:        push to GitHub and import the repo on Vercel (zero configuration),
               or run `vercel deploy` from this folder.

The app only reads model/*.json, which notebooks/credit_strategy.ipynb exports.
"""
import json
from pathlib import Path

from flask import Flask, g, jsonify, redirect, render_template, request

from creditapp.batch import MAX_ROWS, BatchError, score_csv, score_xlsx
from creditapp.content import EXAMPLES, glossary
from creditapp.currency import BASE, CURRENCIES, Rates, display_for
from creditapp.engine import RAW_FIELDS, ScorecardEngine
from creditapp import i18n
from creditapp.i18n import LANGS, localise_result, word
from creditapp.pro import LEVELS
from creditapp.security import apply_headers
from creditapp.validation import MONEY_FIELDS, MONTH_NAMES, RULES, STATUS_OPTIONS, ValidationError, parse_customer

BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = BASE_DIR / "model"
MAX_UPLOAD_MB = 2
CURRENCY_COOKIE = "currency"
THEME_COOKIE = "theme"
LANG_COOKIE = "lang"
LEVEL_COOKIE = "level"
THEMES = ("light", "dark", "system")
COOKIE_AGE = 365 * 24 * 3600

# Static files live in public/ so Vercel serves them from its CDN; Flask serves the same
# folder when you run the app locally.
app = Flask(__name__, static_folder="public/static", static_url_path="/static")
app.config["MAX_CONTENT_LENGTH"] = MAX_UPLOAD_MB * 1024 * 1024
app.json.sort_keys = False

ENGINE = ScorecardEngine.load(MODEL_DIR / "scorecard.json")
RATES = Rates()
with open(MODEL_DIR / "holdout.json", encoding="utf-8") as fh:
    HOLDOUT = json.load(fh)
with open(MODEL_DIR / "metrics.json", encoding="utf-8") as fh:
    METRICS = json.load(fh)
SAMPLES = HOLDOUT["samples"]
# Score a customer opens on a declined customer who really did default, so the reason codes show straight away
DEFAULT_SAMPLE = next((i for i, s in enumerate(SAMPLES) if s["score"] < ENGINE.cutoff and s["defaulted"]), 0)

# Dashboard economics: net margin = interest rate x (1 - tax) - cost of funds and servicing.
# The cost is set so that, before tax, the margin is the model's own policy margin (15%).
DEFAULT_APR = 0.24
DEFAULT_COST = round(DEFAULT_APR - ENGINE.model["policy"]["margin"], 4)


def starting_margin(display):
    """Net margin at the Strategy page's starting settings for this currency (its tax rate applied)."""
    return DEFAULT_APR * (1 - display.currency.tax) - DEFAULT_COST


def holdout_profit(display, approve):
    """NT$ profit on the holdout customers whose score passes `approve`, at the Strategy page's starting
    settings, so the Overview and the Strategy page always show the same figures."""
    rows, m, l = HOLDOUT["rows"], starting_margin(display), ENGINE.model["policy"]["lgd"]
    return sum((-l if y else m) * e for s, y, e in zip(rows["s"], rows["y"], rows["e"]) if approve(s))


GLOSSARY = {(lang, level): glossary(ENGINE, lang, level) for lang in LANGS for level in LEVELS}
# plain names for the four policies in metrics.json, in the order the notebook writes them
POLICY_NAMES = ["Say yes to everyone", "Simple rule: no to anyone already late",
                "Scorecard, pass mark {cutoff}", "AI model (gradient boosting)"]
# every string dashboard.js shows, translated on the server and sent with the page data
JS_STRINGS = [
    "Your pass mark", "Most profit",
    "Profit ({symbol} million)", "Share of customers who get credit", "Loss",
    "Approve {pct} of customers", "Scorecard: {money}", "AI model: {money}",
    "Turned down", "Keep their credit", "Pass mark {cutoff}", "Score",
    "Out of 100 customers, how many missed a payment", "Scores {from} to {to}",
    "{n} customers", "{k} in 100 missed a payment", "turned down at this pass mark", "keep their credit at this pass mark",
    "Say yes to everyone", "Simple rule: no to anyone already late", "Scorecard, pass mark {cutoff}",
    "AI model, approving the same number", "{rate} approved · {bad} miss a payment",
    "Profit for each way of deciding, at these settings",
    "Gender", "Age", "Female", "Male", "Under 30", "30 to 44", "45 and over",
    "{badA} of those approved miss a payment ({base} of the whole group) · {ratio} vs best-treated group · {n} customers",
    "So each good customer earns the lender {pct} of what they owe (interest after tax, minus costs)",
    "Best pass mark at these settings: {cut} (approve anyone with less than a {pct} chance of missing a payment)",
    "At these settings interest after tax doesn't cover the costs, so no customer is worth approving.",
    "{k} of {n} customers", "compared with {pct} if everyone is approved",
    "of the {n} customers who did miss a payment", "{money} compared with saying yes to everyone",
]


def dashboard_data(display, lang, level):
    m = ENGINE.model
    return {
        "t": {s: i18n.tr(lang, word(level, s)) for s in JS_STRINGS} if (lang, level) != ("en", "simple") else {},
        "meta": {"offset": ENGINE.offset, "factor": ENGINE.factor, "pdo": m["scaling"]["pdo"],
                 "baseScore": m["scaling"]["base_score"], "baseOdds": m["scaling"]["base_odds"],
                 "margin": m["policy"]["margin"], "lgd": m["policy"]["lgd"],
                 "apr": DEFAULT_APR, "cost": DEFAULT_COST,
                 "cutoff": ENGINE.cutoff, "n": HOLDOUT["n"]},
        "currency": {"code": display.code, "symbol": display.symbol, "rate": display.rate,
                     "tax": display.currency.tax},
        "rows": HOLDOUT["rows"],
    }


def local_values(customer, display):
    """An NT$ customer record with its amounts in the display currency, for filling in the form."""
    out = {}
    for field, v in customer.items():
        if field in MONEY_FIELDS:
            v = round(display.from_base(v), 2)
            v = int(v) if v.is_integer() else v
        out[field] = v
    return out


def currency_from(value):
    """A display for a submitted currency code, or for the visitor's chosen currency if it is missing."""
    return display_for(value, RATES) if value in CURRENCIES else g.display


# ---------------------------------------------------------------- every request
@app.before_request
def pick_currency_and_language():
    g.display = display_for(request.cookies.get(CURRENCY_COOKIE, BASE), RATES)
    g.lang = current_lang()
    g.level = current_level()


@app.after_request
def security_headers(response):
    return apply_headers(response)


def current_lang():
    lang = g.get("lang") or request.cookies.get(LANG_COOKIE)
    return lang if lang in LANGS else i18n.DEFAULT


def current_level():
    level = g.get("level") or request.cookies.get(LEVEL_COOKIE)
    return level if level in LEVELS else "simple"


def tr(text, **values):
    """Plain-text `text` in the visitor's language and reading level."""
    return i18n.tr(current_lang(), word(current_level(), text), **values)


def current_theme():
    theme = request.cookies.get(THEME_COOKIE)
    return theme if theme in THEMES else "system"


def current_display():
    # error pages can render before pick_currency has run, so fall back to NT$
    return g.get("display") or display_for(BASE, RATES)


@app.context_processor
def globals_for_templates():
    lang, level = current_lang(), current_level()
    return {"model": ENGINE.model, "engine": ENGINE, "display": current_display(),
            "currencies": CURRENCIES.values(), "glossary": GLOSSARY[lang, level], "theme": current_theme(),
            "lang": lang, "langs": LANGS, "level": level, "levels": LEVELS,
            "t": lambda text, **values: i18n.t(lang, word(level, text), **values)}


@app.template_filter("compact")
def compact_filter(v):
    return current_display().compact(v)


@app.template_filter("millions")
def millions_filter(v, digits=2):
    return current_display().millions(v, digits)


@app.template_filter("cur_text")
def cur_text_filter(s):
    return current_display().text(s)


@app.template_filter("phrase")
def phrase_filter(s):
    return i18n.phrase(current_lang(), s)


@app.template_filter("label")
def label_filter(s):
    return i18n.label(current_lang(), s)


# ---------------------------------------------------------------- pages
@app.get("/")
def home():
    policies = list(METRICS["policies"].values())    # approve everyone, rule, scorecard, gradient boosting
    # profits at the same starting settings as the Strategy page (the visitor's currency sets the tax)
    everyone = dict(policies[0], profit=holdout_profit(g.display, lambda s: True))
    scorecard = dict(policies[2], profit=holdout_profit(g.display, lambda s: s >= ENGINE.cutoff))
    settings = {"apr": f"{DEFAULT_APR:.0%}", "tax": f"{g.display.currency.tax:.0%}", "cost": f"{DEFAULT_COST:.0%}"}
    return render_template("home.html", page="home", everyone=everyone, scorecard=scorecard,
                           settings=settings, metrics=METRICS, test_customers=HOLDOUT["n"])


@app.get("/example")
def example():
    people = [dict(person, key=key, result=localise_result(ENGINE.score(person["customer"], display=g.display), g.lang))
              for key, person in EXAMPLES.items()]
    return render_template("example.html", page="example", people=people)


@app.get("/strategy")
def dashboard():
    return render_template("dashboard.html", sim=dashboard_data(g.display, g.lang, g.level), page="strategy")


def back_with_cookie(name, value, allowed):
    """Redirect to the page the form came from, saving `value` in a cookie if it is one of `allowed`."""
    target = request.form.get("next", "/")
    if not target.startswith("/") or target.startswith(("//", "/\\")):
        target = "/"                        # only ever redirect within this site
    response = redirect(target, code=303)
    if value in allowed:
        response.set_cookie(name, value, max_age=COOKIE_AGE, samesite="Lax", httponly=True, secure=request.is_secure)
    return response


@app.post("/currency")
def set_currency():
    return back_with_cookie(CURRENCY_COOKIE, request.form.get("currency"), CURRENCIES)


@app.post("/theme")
def set_theme():
    return back_with_cookie(THEME_COOKIE, request.form.get("theme"), THEMES)


@app.post("/lang")
def set_lang():
    return back_with_cookie(LANG_COOKIE, request.form.get("lang"), LANGS)


@app.post("/level")
def set_level():
    return back_with_cookie(LEVEL_COOKIE, request.form.get("level"), LEVELS)


def score_check(raw):
    """(result, error) for the score checker; both None when nothing was asked."""
    if raw is None or not raw.strip():
        return None, None
    try:
        value = int(raw.strip())
    except ValueError:
        return None, tr("Type a whole number, like 538.")
    if not ENGINE.min_score <= value <= ENGINE.max_score:
        return None, tr("Scores on this scorecard run from {lo} to {hi}.", lo=ENGINE.min_score, hi=ENGINE.max_score)
    return ENGINE.check_score(value), None


@app.get("/check")
def score_checker():
    check, error = score_check(request.args.get("score"))
    # a ladder of scores 20 points apart, to show how quickly risk falls as the score rises
    ladder = [ENGINE.check_score(s) for s in (ENGINE.min_score, ENGINE.cutoff - 40, ENGINE.cutoff - 20,
                                              ENGINE.cutoff, ENGINE.cutoff + 20, ENGINE.max_score)]
    return render_template("check.html", page="check", check=check, check_error=error, ladder=ladder)


@app.route("/score", methods=["GET", "POST"])
def score():
    errors, result, sample, example_key = {}, None, None, None
    display = g.display
    if request.method == "POST":
        display = currency_from(request.form.get("currency"))
        values = {f: request.form.get(f, "") for f in RAW_FIELDS}
        try:
            result = ENGINE.score(parse_customer(values, to_base=display.to_base(1)), display=display)
        except ValidationError as e:
            errors = {f: i18n.error(g.lang, m) for f, m in e.errors.items()}
        status = 400 if errors else 200
    else:
        if request.args.get("example") in EXAMPLES:     # Aina or Ben from the guided example
            example_key = request.args["example"]
            customer = EXAMPLES[example_key]["customer"]
        else:
            try:
                sample = int(request.args.get("sample", DEFAULT_SAMPLE))
            except ValueError:
                sample = DEFAULT_SAMPLE
            sample = min(max(sample, 0), len(SAMPLES) - 1)
            customer = SAMPLES[sample]["customer"]
        values = local_values(customer, display)
        result = ENGINE.score(customer, display=display)
        status = 200
    if result:
        result = localise_result(result, g.lang)
    return render_template("score.html", page="score", values=values, errors=errors, result=result,
                           sample=sample, samples=SAMPLES, rules=RULES, months=MONTH_NAMES,
                           status_options=STATUS_OPTIONS, form_display=display,
                           examples=EXAMPLES, example_key=example_key), status


def render_batch(**context):
    return render_template("batch.html", page="batch", max_rows=MAX_ROWS, max_mb=MAX_UPLOAD_MB, **context)


@app.route("/batch", methods=["GET", "POST"])
def batch():
    if request.method == "GET":
        return render_batch()
    display = currency_from(request.form.get("currency"))
    upload = request.files.get("file")
    error = None
    name = upload.filename.lower() if upload is not None and upload.filename else ""
    if not name:
        error = "Choose a CSV or Excel file to upload."
    elif name.endswith(".xls"):
        error = "Old .xls files can't be read: in Excel, choose File > Save As > Excel Workbook (.xlsx)."
    elif not name.endswith((".csv", ".xlsx")):
        error = "Only .csv and .xlsx files are accepted."
    if error is None:
        raw = upload.read()
        try:
            if name.endswith(".xlsx"):
                out = score_xlsx(raw, ENGINE, display=display, lang=g.lang)
            else:
                try:
                    text = raw.decode("utf-8-sig")
                except UnicodeDecodeError:
                    raise BatchError("The file must be UTF-8 encoded text (save it from Excel as 'CSV UTF-8', or upload the .xlsx file itself).")
                out = score_csv(text, ENGINE, display=display, lang=g.lang)
        except BatchError as e:
            error = str(e)
    if error:
        return render_batch(error=i18n.error(g.lang, error)), 400
    return render_batch(out=out, filename=upload.filename, file_display=display)


@app.get("/model")
def model_page():
    policies = list(zip(POLICY_NAMES, METRICS["policies"].values()))
    return render_template("model.html", page="model", metrics=METRICS, policies=policies)


@app.get("/api")
def api_docs():
    example = SAMPLES[DEFAULT_SAMPLE]["customer"]
    response = ENGINE.score(example)
    response.pop("attributes")
    # pre-formatted here so the example keeps the field order (Jinja's tojson sorts keys)
    return render_template("api.html", page="api", rules=RULES,
                           example_json=json.dumps(example, indent=2),
                           response_json=json.dumps(response, indent=2),
                           base_url=request.host_url.rstrip("/"))


# ---------------------------------------------------------------- JSON API
@app.post("/api/score")
def api_score():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send a JSON object with the customer's fields."), 400
    cutoff = data.pop("cutoff", None)
    if cutoff is not None and (isinstance(cutoff, bool) or not isinstance(cutoff, int) or not 300 <= cutoff <= 800):
        return jsonify(error="cutoff must be a whole number between 300 and 800."), 400
    code = data.pop("currency", BASE)
    if code not in CURRENCIES:
        return jsonify(error=f"currency must be one of {', '.join(CURRENCIES)}."), 400
    display = display_for(code, RATES)
    try:
        customer = parse_customer(data, to_base=display.to_base(1))
    except ValidationError as e:
        return jsonify(error="Invalid customer record.", fields=e.errors), 400
    return jsonify(ENGINE.score(customer, cutoff, display))


@app.get("/api/health")
def health():
    return jsonify(status="ok", model=ENGINE.model["name"], version=ENGINE.model["version"],
                   attributes=len(ENGINE.features), cutoff=ENGINE.cutoff)


@app.get("/api/rates")
def rates():
    """The exchange rates the app is using right now (units of each currency per NT$1)."""
    out = {}
    for code in CURRENCIES:
        d = display_for(code, RATES)
        out[code] = {"rate": d.rate, "source": d.source, "as_of": d.as_of.isoformat() if d.as_of else None}
    return jsonify(base=BASE, rates=out)


@app.get("/favicon.ico")
def favicon():
    return redirect("/static/favicon.svg", code=307)


# ---------------------------------------------------------------- errors
def _error(status, title, message, **values):
    if request.path.startswith("/api/"):
        return jsonify(error=message.format(**values)), status
    return render_template("error.html", status=status, title=tr(title),
                           message=tr(message, **values)), status


@app.errorhandler(404)
def not_found(_):
    return _error(404, "Page not found", "That page doesn't exist.")


@app.errorhandler(405)
def not_allowed(_):
    return _error(405, "Method not allowed", "That address doesn't accept this kind of request.")


@app.errorhandler(413)
def too_large(_):
    return _error(413, "File too large", "Uploads are limited to {mb} MB.", mb=MAX_UPLOAD_MB)


@app.errorhandler(500)
def server_error(_):
    return _error(500, "Something went wrong", "The server hit an unexpected error. Please try again.")


if __name__ == "__main__":
    app.run(debug=True)
