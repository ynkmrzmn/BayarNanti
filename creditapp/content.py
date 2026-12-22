"""Plain-language content for visitors who don't work in finance: a glossary and two example customers.

Scores and decisions are never written here: the example pages score these customers with the
real engine, so the story always matches the model. Every string here is English; the Malay for
each is in creditapp/lang_ms.py.
"""
from .i18n import tr
from .pro import PRO_GLOSSARY

# One-line explanations shown in the (i) hints next to harder words; {min}, {max} and {cutoff}
# are filled in from the model.
GLOSSARY = {
    "score": "A number from {min} to {max}, made by adding up points for good money habits. Higher means safer.",
    "cutoff": "The pass mark ({cutoff}). Customers at or above it keep their credit; below it, they don't.",
    "default": "Missing a payment: here, not paying the bill that is due next month.",
    "chance": "How likely the customer is to miss next month's payment, based on what happened to similar customers before.",
    "test": "4,800 real customers kept aside while the model was built, so the results show how it does on people it has never seen.",
    "credit_limit": "The most a customer is allowed to spend on credit.",
    "repayment": "Whether the customer paid on time that month, or how many months behind they were.",
    "bill": "What the customer owed on their statement that month.",
    "paid": "How much the customer actually paid back that month.",
    "apr": "What the lender charges a year on the amount owed, including fees.",
    "tax": "Tax the lender pays on its interest and fee income. It reduces profit.",
    "cost": "What it costs the lender to borrow the money it lends out and to run the accounts.",
    "loss": "How much of an unpaid balance is never recovered.",
    "break_even": "The pass mark where approving one more customer stops making money on average.",
    "scorecard": "A points table: each habit is worth some points and the score is the total. Banks use it because every decision can be explained.",
    "ai_model": "Gradient boosting: a more complex machine-learning model, used as a challenger to check whether a fancier model earns more.",
    "rule": "The obvious baseline: say no to anyone who is currently late on a payment.",
    "reasons": "The habits that cost the customer the most points. Lenders give these when they say no.",
    "gini": "A standard measure of how well a model separates people who pay from people who don't: 0 is guessing, 1 is perfect.",
    "psi": "Checks that scores on new customers look like scores on the customers the model learned from. Below 0.10 means stable.",
    "fairness": "Each group's approval rate divided by the best-treated group's. Below 0.80 is a warning sign.",
}


def glossary(engine, lang="en", level="simple"):
    """The glossary in `lang` at a reading level, with the model's numbers filled in."""
    source = PRO_GLOSSARY if level == "pro" else GLOSSARY
    return {k: tr(lang, v, min=engine.min_score, max=engine.max_score, cutoff=engine.cutoff)
            for k, v in source.items()}


def _history(limit, status, bills, paid):
    customer = {"LIMIT_BAL": limit}
    for k in range(6):
        customer[f"PAY_{k + 1}"] = status[k]
        customer[f"BILL_AMT{k + 1}"] = bills[k]
        customer[f"PAY_AMT{k + 1}"] = paid[k]
    return customer


# Two made-up customers (amounts in NT$, month 1 is the most recent).
EXAMPLES = {
    "aina": {
        "name": "Aina",
        "intro": "Aina uses her BayarNanti account for groceries and bills, and clears it every month.",
        "habits": ["Paid in full and on time every month for six months",
                   "Uses only a small part of her credit limit",
                   "Pays back what she owes, not just the minimum"],
        "customer": _history(60_000, [-1] * 6,
                             [9_000, 7_000, 11_000, 6_000, 8_500, 7_500],
                             [7_000, 11_000, 6_000, 8_500, 7_500, 7_200]),
    },
    "ben": {
        "name": "Ben",
        "intro": "Ben has been struggling lately: his balance is close to his limit and he has fallen behind.",
        "habits": ["Two months behind on his payments right now",
                   "Paid nothing last month",
                   "Uses almost all of his credit limit"],
        "advice": ["Catch up on the overdue payments first: that is worth the most points",
                   "Pay something every month, even if it is small",
                   "Bring the balance down below the limit"],
        "customer": _history(20_000, [2, 2, 1, 0, 0, 0],
                             [19_700, 19_300, 18_800, 17_500, 16_200, 15_000],
                             [0, 400, 700, 1_000, 1_200, 1_300]),
    },
}
