import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["LIVE_RATES"] = "0"      # tests never call the exchange-rate service; they use the built-in rates


@pytest.fixture(scope="session")
def engine():
    from creditapp.engine import ScorecardEngine
    return ScorecardEngine.load(ROOT / "model" / "scorecard.json")


@pytest.fixture
def client():
    from app import app
    app.config.update(TESTING=True)
    return app.test_client()


@pytest.fixture
def customer():
    """A valid, ordinary customer record."""
    c = {"LIMIT_BAL": 50000}
    for k in range(1, 7):
        c[f"PAY_{k}"] = 0
        c[f"BILL_AMT{k}"] = 20000
        c[f"PAY_AMT{k}"] = 2000
    return c
