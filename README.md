# Who keeps their credit line next month?

**A credit risk scorecard and lending strategy for BayarNanti, a buy now, pay later product, built on 24,000 real credit card customers.**

[Live web app](https://paylater-credit-strategy.vercel.app) · [Full analysis notebook](notebooks/credit_strategy.ipynb) · [Scorecard points table](outputs/scorecard.csv)

![Profit by approval rate](reports/figures/05_profit_curves.png)

Every month, a consumer lender decides which existing customers can keep spending on credit. Approve too many and defaults eat the margin; approve too few and good customers, and their revenue, walk away. This project builds that decision end to end. It has a transparent, bank-style scorecard, a gradient-boosting challenger, and a cutoff derived from unit economics rather than from model accuracy alone. It ends in a recommendation a credit committee could act on, and it ships as a Flask web app on Vercel. The app has a strategy dashboard, a form that scores one customer, batch CSV scoring and a JSON API.

## What I found

**Approving everyone loses money, and a one-line rule fixes most of it.** On the 4,800 holdout customers, approving everyone loses NT$2.2 million because the 22% of customers who default wipe out the margin on the rest. Declining anyone who is currently late on a payment turns that into a NT$13.8 million profit. Any model has to be judged against that rule, not against "no model".

**The scorecard matches the best achievable profit while explaining every decision.** At its break-even cutoff of 528 points, the scorecard approves 66.5% of customers with an 11.5% default rate and earns NT$14.1 million. That is 2% more than the rule, but a bootstrap over customers puts the 95% interval for the difference at −NT$0.42M to +NT$1.01M. At the profit-maximising cutoff the rule, the scorecard and gradient boosting are statistically indistinguishable, because the profit curve is flat at the top.

**A stronger model earns its keep when the business pushes for growth.** Gradient boosting ranks risk better (Gini 0.569 against 0.521), and at the same 77% approval rate as the rule it lets in fewer defaulters (12.3% against 13.6% for the rule and 13.0% for the scorecard). That edge only turns into money at high approval rates. At 90% approval, gradient boosting earns NT$10.6 million against the scorecard's NT$7.7 million, an advantage of NT$3.0 million with a 95% interval of NT$1.5M to NT$4.6M.

**The cutoff comes from the business, not the model.** Approving a customer pays off when (1 − PD) × margin > PD × loss, so with a 15% net margin and a 60% loss rate the break-even default probability is 20%, which converts to a cutoff of exactly 528 points. A brute-force search for the most profitable cutoff on the validation set also landed on 528. Across plausible assumptions (margin 10 to 20%, loss 45 to 75%), the break-even cutoff moves from 511 to 546 and the approval rate from 42% to 78%. The economics assumptions move the decision far more than the choice of model does, so agreeing them with Finance and Risk is the first job.

**Fairness came at no cost.** Sex, age, education and marital status are never used to score anyone. Adding them back changes the scorecard's Gini by 0.000 and gradient boosting's by 0.0002. At the chosen cutoff, every gender and age group has an approval ratio of 0.90 or higher against the best-treated group, and default rates among approved customers stay within about two percentage points of each other (10.7% to 12.8%).

## Results on the holdout set

All figures are on the 20% test set (4,800 customers), which nothing was tuned on. Profit uses a 15% net margin on good balances and a 60% loss on defaulted balances.

| Policy | Approved | Default rate among approved | Defaulters stopped | Profit |
|---|---|---|---|---|
| Approve everyone | 100.0% | 22.1% | 0.0% | −NT$2.21M |
| Rule: decline anyone currently late | 77.0% | 13.6% | 52.6% | NT$13.83M |
| **Scorecard, score ≥ 528** | **66.5%** | **11.5%** | **65.4%** | **NT$14.10M** |
| Gradient boosting, PD < 20% | 62.9% | 10.7% | 69.7% | NT$13.85M |

| Model | AUC | Gini | KS | Brier |
|---|---|---|---|---|
| Scorecard (8 attributes) | 0.760 | 0.521 | 0.420 | 0.137 |
| Gradient boosting | 0.784 | 0.569 | 0.444 | 0.132 |

The scorecard's Gini is 0.524 on training, 0.526 on validation and 0.521 on test, and the Population Stability Index between the training and test score distributions is 0.002, so the model is neither overfitted nor unstable across samples.

## How it works

**Data.** The UCI *Default of Credit Card Clients* dataset (Yeh & Lien, 2009) covers credit card customers of a Taiwanese bank, with six months of limits, balances, payments and repayment status from April to September 2005. The target is whether the customer missed their October payment. This repository uses the 24,000-customer copy published in the PyCaret datasets repository. Amounts are in New Taiwan dollars. The data is clean apart from a few undocumented category codes, which are folded into "other". The setting maps closely onto a PayLater product: the lender already sees each customer's behaviour and must decide who keeps access to credit next month.

**Features.** Fourteen behavioural features are engineered from the monthly history. They cover how late a customer has paid, how much of their limit they use, how their balance has moved, how much of each bill they pay off, and how much money actually arrives. Each can be explained to a customer in one sentence. Demographics are excluded by design and used only for the fairness audit.

**Scorecard.** Each feature is binned with a monotonic Weight of Evidence algorithm written from scratch ([`src/woe.py`](src/woe.py)). It starts from fine quantile bins, merges bins holding under 5% of customers, then merges neighbours until the default rate moves in one direction only, so paying more of your bill can never cost you points. Features are ranked by Information Value. The selection step drops features with low IV, features correlated above 0.7 with a stronger one, features whose coefficient has the wrong sign, and features that move the score by fewer than 3 points. A logistic regression on the WOE values is then scaled to points (600 points = 50:1 good:bad odds, 20 points to double the odds). The final scorecard has 8 attributes, and anyone can recompute a score by hand from [`outputs/scorecard.csv`](outputs/scorecard.csv).

**Challenger.** A gradient-boosting model (scikit-learn `HistGradientBoostingClassifier`) gets the engineered features plus all raw monthly columns, again without demographics, with early stopping on an internal validation split.

**Decision layer.** Each customer's balance is treated as the amount at risk. Profit curves, the break-even cutoff, a sensitivity grid and a 2,000-sample bootstrap of profit differences turn model scores into a policy. Every declined customer gets reason codes: the three attributes where they lost the most points compared with the best bin, which is the standard adverse-action method.

**Validation design.** The data is split 60/20/20 into train, validation and test, stratified on the target. Binning, the scorecard and the challenger are fitted on training data only. The validation set checks the cutoff choice, and every reported result comes from the test set.

## Recommendation

I would run the scorecard as the champion model at the break-even cutoff. It earns as much as anything else at a profit-maximising cutoff, every decision comes with reasons a customer and a regulator can understand, and it is cheap to govern. Gradient boosting should run alongside it in shadow mode, scoring the same customers without making decisions. If the business decides to push approval rates above roughly 85% for growth, that is the point to promote it (with SHAP-based reason codes), because that is where its better ranking is worth millions. Before any of this goes live, the margin and loss assumptions need to be agreed with Finance and Risk, since they move the approval rate by over 30 percentage points.

**Monitoring plan.** Each month I would track the score distribution's PSI against the development sample (investigate above 0.10, rebuild above 0.25), the actual default rate by score band against the predicted rate, the Gini on newly matured outcomes (review if it falls more than 5 points), approval and default rates by gender and age group, and the share of declines by top reason code, which often reveals data problems first.

## Limitations

The data is from 2005 and from one bank, so the patterns illustrate the method rather than describe today's borrowers. "Default" here means missing one payment, and many such customers later recover, which is why the loss assumption should be read as an expected loss per missed payment rather than a write-off rate. The margin and loss figures are illustrative assumptions, not any lender's real numbers. The dataset has no application dates, so an out-of-time validation (training on older customers and testing on newer ones, which is standard in credit risk) was not possible. Exposure is simplified to the current statement balance. With 4,800 test customers, profit differences of a few percent are within sampling noise, which is why every comparison comes with a bootstrap interval.

## The web app

The model ships as a Flask app (`app.py`) written for visitors without a finance background: plain wording throughout, (i) hints that explain harder terms in one line (`creditapp/content.py`), an **Overview** page that explains the project in four steps, and a **Guided example** that scores two made-up customers, Aina and Ben, with the live model and shows why one keeps her credit and the other doesn't. **Strategy** (`/strategy`) is the dashboard: drag the cutoff, the interest rate, the tax on interest and fee income, the cost of funds and the loss rate, and watch approval rate, default rate and profit move on the 4,800 holdout customers. Two charts explain the trade-off in plain words: profit as more customers are approved (with the peak and the visitor's pass mark marked, and the loss zone shaded), and how many in every 100 customers missed a payment in each score group, coloured by which side of the pass mark they fall. The fairness view sits underneath. **Score a customer** takes a credit limit and six months of history and returns the score, the decision, the chance of default, the three reason codes and the points for every attribute. **Score checker** turns any score into a chance of default and an approve or decline, and explains where the cutoff comes from. **Batch scoring** takes an Excel (.xlsx) or CSV file of up to 10,000 customers and returns the results as Excel or CSV. Excel files are read and written with the standard library (`creditapp/xlsx.py`), so the app still needs nothing but Flask. If the file also has a `default` column, it shows how the decisions would have played out. The ☰ menu next to the currency picker holds **Model** (the policy comparison and the full points table), **API** (documents `POST /api/score`, `GET /api/health` and `GET /api/rates`) and a light, dark or automatic **appearance** switch.

**Languages.** The ☰ menu switches every page between English and Bahasa Melayu. English is the source text; `creditapp/lang_ms.py` holds the Malay for each string, and `creditapp/i18n.py` also translates the text the engine builds (habit names, levels such as "2+ months late", reasons) and the validation and upload messages, so a decision and its reasons read naturally in either language. Batch result files follow the page language. The JSON API always answers in English. A test fails if any string on any page has no Malay entry.

**Wording.** The ☰ menu also switches between **Simple** wording (the default, for visitors without a finance background) and **Professional** wording, which uses the terms a credit risk team expects: cutoff, PD, bad rate, LGD, capture rate, reason codes, adverse impact ratio. `creditapp/pro.py` maps each simple English string to its professional version before translation, so both levels work in both languages; numbers and decisions are identical. Tests check that every professional string replaces a real page string, keeps its placeholders and has a Malay entry.

**Currencies.** A picker in the top bar switches every page between New Taiwan dollars (NT$), Malaysian ringgit (RM) and US dollars (US$). The scorecard was built on Taiwanese data, so amounts entered in RM or US$ are converted to NT$ before scoring and everything shown (bin descriptions, reasons, profit) is converted back: the currency never changes a score. Exchange rates come from [open.er-api.com](https://open.er-api.com) (free, no key), refresh every six hours and fall back to built-in rates if the service is unreachable (`creditapp/currency.py`). The tax default changes with the currency (Taiwan 5% business receipts tax on banks, Malaysia 8% service tax on fee-based financial services, US none) and stays adjustable on the dashboard; tax rates are illustrative and should be checked against current rules.

The app never loads pandas or scikit-learn. The notebook exports the scorecard's bin edges and points to `model/scorecard.json`, and `creditapp/engine.py` scores customers from that file in pure Python. That keeps the deployed function to a single dependency (Flask), so it starts fast and stays far inside Vercel's bundle limit. A test confirms that the engine reproduces the notebook's score exactly for all 24,000 customers.

## Security

The app is built for untrusted input. Every field from the form, the API and each CSV row goes through one validator (`creditapp/validation.py`). It parses values explicitly, rejects NaN, infinity, booleans and over-long strings, enforces ranges, and reports every bad field in plain language. Uploads are capped at 2 MB and 10,000 rows, must be UTF-8 CSV or .xlsx files (Excel files that declare a DTD or unpack to more than 40 MB are refused), and are processed in memory without being stored. Downloaded results are protected against formula injection. The Excel results store every text cell as a plain string, which Excel never runs; in the CSV, any cell that starts with `=`, `+`, `-`, `@`, a tab or a carriage return is prefixed with an apostrophe, so a malicious customer ID can't run as a spreadsheet formula. Every response carries a strict Content Security Policy (no inline scripts, no framing) plus `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` and `Permissions-Policy` headers. Templates are auto-escaped, and a test checks that script injection through a form field is neutralised. Error pages never show stack traces. The app has no login and no database, so there are no sessions, passwords or stored personal data to protect, and CSRF tokens would add nothing. The only cookies are the chosen display currency, language and colour theme (HttpOnly, SameSite=Lax), and both pickers only ever redirect back to a page on the same site.

## Repository structure

```
BayarNanti/
├── app.py                         Flask app: routes, pages, JSON API (Vercel entrypoint)
├── creditapp/
│   ├── engine.py                  pure-Python scoring engine (features, bins, points, reasons)
│   ├── currency.py                currencies, live exchange rates, money formatting
│   ├── content.py                 plain-language glossary and the guided-example customers
│   ├── i18n.py                    English / Bahasa Melayu switch and translation of engine text
│   ├── lang_ms.py                 the Malay for every string on the pages
│   ├── validation.py              strict input validation
│   ├── batch.py                   CSV and Excel scoring and results files
│   ├── xlsx.py                    minimal .xlsx reader and writer (standard library only)
│   └── security.py                security headers, CSV formula-injection guard
├── model/                         exported by the notebook, read by the app
│   ├── scorecard.json             bin edges and points
│   ├── holdout.json               holdout results for the dashboard
│   └── metrics.json               model and policy metrics
├── templates/                     Jinja2 pages (home, example, dashboard, score, check, batch, model, api, error)
├── public/static/                 CSS, JavaScript, favicon, sample CSV (served by Vercel's CDN)
├── tests/                         pytest suite (145 tests)
├── notebooks/
│   ├── credit_strategy.ipynb      the full analysis, executed, with narrative
│   └── build_notebook.py          generates the notebook from source
├── src/                           analysis code: features, WOE binning, scorecard, strategy, plots, export
├── data/credit_card_default.csv   source data (24,000 customers)
├── outputs/scorecard.csv          the points table as a spreadsheet
├── reports/figures/               charts used in the notebook and README
├── .vscode/                       run and debug configs, test settings, recommended extensions
├── requirements.txt               web app dependencies (what Vercel installs)
├── requirements-dev.txt           everything for the notebook and tests
├── vercel.json                    keeps data, notebooks and tests out of the deployed bundle
└── .python-version                Python 3.12, used by Vercel
```

## Run it in VS Code

Open the folder in VS Code and accept the recommended extensions. Then create a virtual environment and install everything. On Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
```

On macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
```

Select the `.venv` interpreter when VS Code asks. To start the app, open **Run and Debug** and choose **Flask: run the web app** (or press F5), then visit http://127.0.0.1:5000. From a terminal, `flask --app app run --debug` does the same. Run the tests from the Testing panel, or with `pytest`.

## Retrain the model

The notebook is the single source of the model. After changing anything in `src/` or the notebook, rebuild and rerun it from the `notebooks` folder:

```bash
python build_notebook.py
jupyter nbconvert --to notebook --execute --inplace credit_strategy.ipynb
```

This takes a few seconds. It refreshes every figure, `outputs/scorecard.csv`, the sample upload file and the three files in `model/`. Restart the app to pick up the new model, and run `pytest` to confirm the app still matches the notebook.

## Deploy to Vercel

Push the repository to GitHub, then on [vercel.com/new](https://vercel.com/new) import it. Vercel detects Flask from `requirements.txt` and `app.py` with no build settings needed, serves `public/` from its CDN, and runs the app as a single Vercel Function on Python 3.12. Every later push to `main` redeploys automatically, and every other branch gets a preview URL. To deploy from your own machine instead, install the [Vercel CLI](https://vercel.com/docs/cli) and run `vercel deploy` from the project folder (add `--prod` for production).

## Data source

Yeh, I. C., & Lien, C. H. (2009). The comparisons of data mining techniques for the predictive accuracy of probability of default of credit card clients. *Expert Systems with Applications*, 36(2), 2473–2480. Dataset: [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/350/default+of+credit+card+clients), CC BY 4.0.
