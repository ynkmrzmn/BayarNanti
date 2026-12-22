"""Professional wording: the same pages in the terms a credit risk team uses.

The site has two reading levels. "Simple" is the default and is the English written in the
templates, the code and dashboard.js. "Professional" swaps some of those strings for the
industry terms below (cutoff, PD, bad rate, LGD, reason codes...), before translation, so the
Malay for each professional string lives in creditapp/lang_ms.py like every other string.
A string not listed here reads the same at both levels. Numbers never change.

Each value keeps exactly the {placeholders} of its key; tests/test_i18n.py checks this.
"""

LEVELS = {"simple": "Simple", "pro": "Professional"}
DEFAULT = "simple"

PRO = {
    # ---------------------------------------------------------------- overview
    "Who should keep their BayarNanti credit next month?":
        "Credit line management for a buy now, pay later book",
    'Every month, a "buy now, pay later" company has to decide which customers can keep spending on credit. Say yes to too many and unpaid bills wipe out the profit; say yes to too few and good customers walk away. This project builds the tool that makes that decision: fairly, profitably and with a clear reason every time.':
        "A behavioural scorecard decides each month which existing accounts keep their credit line. It combines monotonic WOE binning, a gradient-boosting challenger and a cutoff set from unit economics, with reason codes on every decline and no protected attributes in the model.",
    "instead of a {money} loss, tested on {n} real customers {h}":
        "against a {money} loss under approve-all, on a {n}-account holdout {h}",
    "customers who would have missed a payment are spotted before it happens":
        "defaulters declined at the cutoff (capture rate)",
    "comes with the reasons behind it, and age and gender are never used":
        "carries adverse-action reason codes; age and gender are excluded from the model",
    "The problem in one minute": "The business problem",
    "Think of lending money to 100 friends. Most pay you back with a small thank-you; a few never do. The question is who you keep lending to. Below is what each choice would have made or lost on {n} real customers ({symbol}M = millions).":
        "Profit under three policies on the {n}-account holdout ({symbol}M = millions). Approve-all is loss-making because credit losses on defaulters outweigh the margin on performing accounts.",
    "Lend to everyone": "Approve all",
    "Profit assumes a {apr} interest rate, {tax} tax on interest and fees and a {cost} cost of lending: the same starting settings as the Strategy page, where you can change them.":
        "Profit at the Strategy page's starting assumptions: APR {apr}, tax on interest and fee income {tax}, cost of funds and servicing {cost}.",
    "Lend to no one": "Decline all",
    "Lend wisely": "Scorecard at break-even",
    "a loss: the few who never pay back cost more than everyone else earns":
        "credit losses exceed the margin earned on performing accounts",
    "no risk, but no income either, and good customers leave":
        "no losses, no revenue, and attrition of good accounts",
    "a profit: keep lending to the {k} in 100 customers most likely to pay back":
        "{k}% approval rate at the break-even cutoff",
    "How it works, in four steps": "Methodology",
    "Learn from the past": "Development data",
    "Look at 24,000 real credit card customers: how they paid over six months, and who missed their next payment.":
        "24,000 credit card accounts with six months of repayment status, bills and payments. The target is default on the following month's payment; the data is split 60/20/20 into development, validation and holdout.",
    "Turn habits into points": "WOE scorecard",
    "Paying on time, paying the full bill and not maxing out the card each earn points. Add them up to get a score {h}.":
        "Monotonic WOE binning, IV-based attribute selection and a logistic regression on WOE values, scaled to points. The score {h} is the sum of attribute points.",
    "Set a pass mark with money maths": "Profit-based cutoff",
    "One unpaid bill costs about as much as {k} good customers earn, which puts the pass mark at {cutoff} {h}.":
        "Break-even PD = margin / (margin + LGD). One default costs about the margin of {k} performing accounts, which gives a cutoff of {cutoff} {h}.",
    "Explain and check every decision": "Reason codes and fairness",
    "Customers who are turned down get the reasons {h}, and approval rates are checked across age and gender groups.":
        "Every decline carries its top reason codes {h}, and adverse impact ratios are monitored by age and gender.",
    "How strict should we be?": "Cutoff strategy",
    "Move the pass mark and watch profit and missed payments change":
        "Trade off approval rate, bad rate and profit by moving the cutoff",
    "Enter six months of history and get a decision with reasons":
        "Score one account: PD, decision and reason codes",
    "What does 538 mean?": "Score to PD",
    "Turn any score into a chance of missing a payment":
        "Map any score to its PD and the accept or decline decision",
    "Upload a spreadsheet and download every decision":
        "Score a portfolio file and back-test it against outcomes",
    "Every habit and its points, so anyone can check a decision by hand":
        "Bins, points and default rates for every attribute",

    # ---------------------------------------------------------------- strategy dashboard
    "Strategy simulator · results on {n} test customers the model never saw {h}":
        "Strategy simulator · {n}-account holdout {h}",
    "How strict should the lender be?": "Cutoff strategy and profitability",
    'Saying yes to everyone loses money. A simple "no to anyone already late" rule fixes most of that, and the scorecard does slightly better while explaining every decision. A more complex AI model only earns more when the company wants to approve almost everyone.':
        'Approve-all is loss-making. A "decline if currently delinquent" rule recovers most of the profit; the scorecard adds a small, statistically insignificant uplift with full explainability. The gradient-boosting challenger only pays off at high approval rates.',
    "Profit if we approve everyone, compared with the scorecard at your pass mark":
        "Approve-all profit, against the scorecard at your cutoff",
    "The scorecard's extra profit over the simple rule {h}, at your pass mark":
        "Scorecard uplift over the delinquency rule {h}, at your cutoff",
    "These figures follow the pass mark and settings below.":
        "These figures follow the cutoff and assumptions below.",
    "Extra profit from the AI model {h} when approving 90% of customers":
        "Gradient-boosting uplift {h} at a 90% approval rate",
    "Choose the pass mark, see what happens": "Cutoff simulator",
    "Everyone with a score {h} at or above the pass mark keeps their credit. Customers who pay back earn the lender interest; customers who don't cost it part of what they owe. Move the sliders to see the trade-off, or press the button to find the pass mark that earns the most.":
        "Accounts scoring {h} at or above the cutoff are approved. Performing accounts earn the net margin on their balance; defaulted accounts lose LGD times their balance. Adjust the economics, or solve for the profit-maximising cutoff.",
    "Pass mark (score cutoff) {h}": "Score cutoff {h}",
    "Interest charged (APR) {h}": "APR {h}",
    "A year, as a share of what the customer owes": "Annual rate on the outstanding balance",
    "Tax on interest and fees {h}": "Tax on interest and fee income {h}",
    "Cost of lending {h}": "Cost of funds and servicing {h}",
    "Lost if unpaid {h}": "Loss given default (LGD) {h}",
    "Share of the unpaid balance never recovered": "Share of the defaulted balance not recovered",
    "Find the best pass mark": "Solve for break-even cutoff",
    "Customers approved": "Approval rate",
    "Of those, how many miss a payment {h}": "Bad rate among approved {h}",
    "Missed payments avoided": "Capture rate (defaulters declined)",
    "Profit on the test customers": "Holdout profit",
    "Approving more people earns more, up to a point": "Profit by approval rate",
    "Read it left to right. On the left the lender is strict and only the safest customers get credit; on the right almost everyone does. Profit rises at first, peaks, then falls once the extra customers cost more in unpaid bills than they bring in. Below the zero line the lender is losing money.":
        "Profit for the scorecard and the gradient-boosting challenger as the approval rate rises. Profit peaks where the marginal account's PD reaches break-even, then falls once marginal expected losses exceed margin. Below zero the book is loss-making.",
    "Lower scores miss more payments": "Bad rate by score band",
    "Each bar is a group of customers with similar scores. Its height shows how many in every 100 of them missed a payment. Grey bars are turned down at your pass mark; orange bars keep their credit. Move the pass mark to see the line shift.":
        "Observed default rate per score band on the holdout. Bands below the cutoff are declined (grey); bands at or above it are approved (orange). The rank ordering should be monotonic.",
    "AI model": "Gradient boosting",
    "Your pass mark": "Your cutoff",
    "Keep their credit": "Approved",
    "Turned down": "Declined",
    "Is it fair?": "Fairness and adverse impact",
    "Gender, age, education and marital status are never used to score anyone. They are used only here, to check who gets approved. Bars show each group's approval rate at the pass mark above; underneath is how often approved people in that group miss a payment, and how the group compares with the best-treated one {h}.":
        "Gender, age, education and marital status are excluded from the model and used only for monitoring. Bars show each group's approval rate at the cutoff above, with the bad rate among approved accounts and the adverse impact ratio against the best-treated group {h}.",
    "At the pass mark of {cutoff}, every group is approved at least 90% as often as the best-treated group, well above the 80% warning line. Customers under 30 are approved least often: in this data they have much lower credit limits (typically {young} against {mid} for 30 to 44) and are more often behind on payments, both of which the scorecard does see. Once approved, every group misses payments at a similar rate.":
        "At a cutoff of {cutoff}, every group's adverse impact ratio is at least 0.90, well above the four-fifths (0.80) threshold. Under-30s have the lowest approval rate, driven by lower credit limits (typically {young} against {mid} for ages 30 to 44) and higher delinquency, both legitimate model inputs. Bad rates among approved accounts are similar across groups.",

    # dashboard.js
    "Most profit": "Max profit",
    "Share of customers who get credit": "Approval rate",
    "Approve {pct} of customers": "Approval rate {pct}",
    "AI model: {money}": "Gradient boosting: {money}",
    "Pass mark {cutoff}": "Cutoff {cutoff}",
    "Out of 100 customers, how many missed a payment": "Bad rate (%)",
    "{k} in 100 missed a payment": "Bad rate {k}%",
    "turned down at this pass mark": "declined at this cutoff",
    "keep their credit at this pass mark": "approved at this cutoff",
    "Say yes to everyone": "Approve all",
    "Simple rule: no to anyone already late": "Rule: decline if currently delinquent",
    "Scorecard, pass mark {cutoff}": "Scorecard, cutoff {cutoff}",
    "AI model, approving the same number": "Gradient boosting, same approval rate",
    "{rate} approved · {bad} miss a payment": "{rate} approval rate · {bad} bad rate",
    "Profit for each way of deciding, at these settings": "Profit by policy at these settings",
    "{badA} of those approved miss a payment ({base} of the whole group) · {ratio} vs best-treated group · {n} customers":
        "Bad rate {badA} among approved ({base} for the whole group) · AIR {ratio} · {n} accounts",
    "So each good customer earns the lender {pct} of what they owe (interest after tax, minus costs)":
        "Net margin on performing balances: {pct} (APR after tax, less cost of funds and servicing)",
    "Best pass mark at these settings: {cut} (approve anyone with less than a {pct} chance of missing a payment)":
        "Break-even cutoff at these settings: {cut} (approve if PD is below {pct})",
    "At these settings interest after tax doesn't cover the costs, so no customer is worth approving.":
        "Net margin is negative at these settings, so no account is profitable to approve.",
    "compared with {pct} if everyone is approved": "against {pct} under approve-all",
    "of the {n} customers who did miss a payment": "of the {n} defaulters",
    "{money} compared with saying yes to everyone": "{money} against approve-all",
    "AI model (gradient boosting)": "Gradient-boosting challenger",

    # ---------------------------------------------------------------- score checker
    "What does a score mean?": "Score to PD lookup",
    "Type any score {h1} to see the chance that the customer won't pay back next month, and whether it passes the pass mark of {cutoff} {h2}.":
        "Enter a score {h1} to get its probability of default (PD) and the decision at the cutoff of {cutoff} {h2}.",
    "{pct} chance of not paying back next month": "PD {pct} (default next month)",
    "{n} points above the cutoff of {cutoff}, so the customer keeps their credit.":
        "{n} points above the cutoff of {cutoff}: approve.",
    "1 point above the cutoff of {cutoff}, so the customer keeps their credit.":
        "1 point above the cutoff of {cutoff}: approve.",
    "Exactly on the cutoff of {cutoff}, so it just passes.": "On the cutoff of {cutoff}: approve.",
    "1 point below the cutoff of {cutoff}, so the credit is paused.": "1 point below the cutoff of {cutoff}: decline.",
    "{n} points below the cutoff of {cutoff}, so the credit is paused.":
        "{n} points below the cutoff of {cutoff}: decline.",
    "Type a score on the left to see what it means.": "Enter a score to see its PD and decision.",
    "Every 20 points halves the risk": "Odds double every 20 points",
    "The scorecard is scaled so that each extra 20 points doubles the odds of paying back. These are scores 20 points apart, with the chance of not paying back at each one.":
        "Scaling: score = offset + factor × ln(good:bad odds), with 20 points to double the odds (PDO). PD at scores 20 points apart:",
    "Why the pass mark is {cutoff}": "Break-even cutoff: {cutoff}",
    "The cutoff comes from money, not from the model: it is the score where a customer stops being worth the risk.":
        "The cutoff is set from unit economics, not from model accuracy: approve while expected margin exceeds expected loss.",
    "A customer who pays back": "Performing account",
    "of their balance earned": "net margin on the balance",
    "A customer who doesn't": "Defaulted account",
    "of their balance lost": "LGD on the balance",
    "So one bad customer cancels out": "One default offsets",
    "good customers": "performing accounts",
    "chance of default, which is a score of {cutoff}": "break-even PD = margin / (margin + LGD), a score of {cutoff}",

    # ---------------------------------------------------------------- score a customer
    "Fill in six months of a customer's history, or load a real one, and the app tells you whether they keep their credit, their chance of missing a payment, and the reasons.":
        "Enter a credit limit and six months of repayment status, bills and payments, or load a holdout account, to get the score, PD, decision and reason codes.",
    "✓ Keeps the credit": "✓ Approve",
    "✕ Credit paused": "✕ Decline",
    "Chance of missing next month's payment {h1}: {pct} (pass mark {cutoff} {h2})":
        "PD {h1}: {pct} (cutoff {cutoff} {h2})",
    "Habits that cost the most points {h}": "Reason codes {h}",
    "Points for each habit": "Attribute points",
    "Habit": "Attribute",
    "This customer": "Value",
    "Paid on time? {h}": "Repayment status {h}",

    # ---------------------------------------------------------------- model
    "{n} money habits · learned from 14,400 customers · tested on 4,800 it never saw {h}":
        "{n} attributes · developed on 14,400 accounts · validated on a 4,800-account holdout {h}",
    "How the scorecard works": "Scorecard specification",
    "Each money habit is split into a few levels, and each level is worth a fixed number of points. A customer's score is simply the total, so anyone can check a decision by hand and explain it in plain words.":
        "Each attribute is binned with monotonic WOE, and each bin carries fixed points from a logistic regression on the WOE values. The score is the sum of points, so every decision can be reproduced and explained.",
    "How well it tells good from risky customers: Gini {h} on the test customers (AI model: {gb})":
        "Gini {h} on the holdout (gradient boosting: {gb})",
    "Stability check {h}: new customers score like the ones it learned from (below 0.10 is stable)":
        "PSI {h}, development against holdout (below 0.10 is stable)",
    "The pass mark {h}, worked out from profit; trying every pass mark on separate data also landed on {best}":
        "Break-even cutoff {h}; a cutoff sweep on the validation set also selected {best}",
    "Four ways of deciding, compared on the test customers": "Policy comparison on the holdout",
    "Profit assumes the lender earns {margin} of what a good customer owes and loses {lgd} of what a customer who doesn't pay owes. So a customer is worth approving when their chance of missing a payment is below {be}.":
        "Assumes a net margin of {margin} on performing balances and an LGD of {lgd}, which gives a break-even PD of {be}.",
    "Way of deciding": "Policy",
    "Of those, miss a payment": "Bad rate",
    "Miss a payment": "Bad rate",
    "Avoided": "Capture rate",
    "At this pass mark the simple rule, the scorecard and the AI model earn about the same: the differences are small enough to be chance. The AI model pulls ahead when the company approves almost everyone: at 90% approved it earns about {money} more.":
        "At this cutoff the rule, the scorecard and gradient boosting are within noise of each other. Gradient boosting pulls ahead at high approval rates: at 90% approval it earns about {money} more.",
    "The points table": "Points table",
    "Every {pdo} extra points roughly halves the risk. Within each habit, better behaviour always earns at least as many points, never fewer. When a customer is turned down, the reasons {h} are the habits where they lost the most points compared with the best level. The bars show how often customers at each level missed a payment.":
        "PDO is {pdo}. Points are monotonic in risk within each attribute. Reason codes {h} are the attributes with the largest points shortfall against their best bin. Bars show the development default rate per bin.",
    "Level": "Bin",

    # ---------------------------------------------------------------- batch
    "Keep their credit (pass mark {cutoff}) {h}": "Approval rate (cutoff {cutoff}) {h}",
    "Average chance of missing a payment {h}": "Average PD {h}",
    "How these decisions would have played out": "Back-test against observed outcomes",
    "Most common reason for saying no {h}": "Top decline reason codes {h}",
    "Chance of default": "PD",
    "Main reasons": "Reason codes",
}

# The (i) hints in professional wording: same keys and placeholders as content.GLOSSARY.
PRO_GLOSSARY = {
    "score": "Sum of attribute points on a log-odds scale, from {min} to {max}. Higher means lower PD.",
    "cutoff": "Score cutoff ({cutoff}): accounts at or above it are approved, below it declined.",
    "default": "Target event: non-payment of the bill due next month.",
    "chance": "Probability of default (PD) next month, from the scorecard's calibrated log-odds.",
    "test": "A 20% random holdout of 4,800 accounts, never used in development or cutoff selection.",
    "credit_limit": "The account's credit line (exposure ceiling).",
    "repayment": "Monthly delinquency status: paid in full, revolving, or months past due.",
    "bill": "Statement balance for the month.",
    "paid": "Payment received in the month.",
    "apr": "Annual percentage rate on the outstanding balance, including fees.",
    "tax": "Tax on interest and fee income; it reduces the net margin.",
    "cost": "Cost of funds plus servicing cost, as a share of the balance.",
    "loss": "Loss given default (LGD): share of a defaulted balance not recovered.",
    "break_even": "The cutoff where expected margin equals expected loss: PD = margin / (margin + LGD).",
    "scorecard": "Logistic regression on WOE-binned attributes, scaled to points. Fully explainable and easy to govern.",
    "ai_model": "HistGradientBoostingClassifier challenger on engineered and raw features, run in shadow mode.",
    "rule": "Benchmark policy: decline any account currently past due.",
    "reasons": "Adverse-action reason codes: the attributes with the largest points shortfall against their best bin.",
    "gini": "Gini = 2 × AUC − 1: rank-ordering power from 0 (random) to 1 (perfect).",
    "psi": "Population Stability Index of the score distribution. Below 0.10 stable, above 0.25 rebuild.",
    "fairness": "Adverse impact ratio: each group's approval rate over the best-treated group's. Below 0.80 fails the four-fifths rule.",
}
