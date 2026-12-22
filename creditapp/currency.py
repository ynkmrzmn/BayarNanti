"""Currencies: convert amounts between the model's base currency (NT$) and the one the user picks.

The scorecard was trained on Taiwanese data, so every money bin is in NT$. Amounts a user
types in another currency are converted to NT$ before scoring, and every amount shown is
converted back. A customer's score never depends on the currency, only how money is shown.

Exchange rates come from open.er-api.com (free, no key, updated daily) and are cached in
memory. If the service can't be reached the app keeps the last good rates, or falls back
to the built-in rates below, so a page never fails because of it.
"""
import json
import os
import re
import threading
import time
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone

BASE = "TWD"
RATES_URL = "https://open.er-api.com/v6/latest/TWD"
REFRESH_SECONDS = 6 * 3600       # the service updates once a day
RETRY_SECONDS = 10 * 60          # after a failed fetch, don't try again on every request
TIMEOUT_SECONDS = 3


@dataclass(frozen=True)
class Currency:
    code: str
    symbol: str
    name: str
    fallback_rate: float   # units of this currency per NT$1 (market rate on 20 Dec 2026)
    tax: float             # default tax on the lender's interest and fee income (an editable assumption)
    tax_note: str


CURRENCIES = {c.code: c for c in (
    Currency("TWD", "NT$", "New Taiwan dollar", 1.0, 0.05,
             "Taiwan: banks pay a 5% gross business receipts tax on core income."),
    Currency("MYR", "RM", "Malaysian ringgit", 0.126406, 0.08,
             "Malaysia: 8% service tax on fee-based financial services; interest itself is exempt."),
    Currency("USD", "US$", "US dollar", 0.03019, 0.0,
             "US: no sales-type tax on interest income (income tax is not modelled)."),
)}


class Rates:
    """Exchange rates from NT$ to each currency, refreshed in the background of normal requests."""

    def __init__(self, url=RATES_URL, live=None):
        self.url = url
        self.live = os.environ.get("LIVE_RATES", "1") != "0" if live is None else live
        self._lock = threading.Lock()
        self._rates, self._as_of, self._next_check = None, None, 0.0

    def _fetch(self):
        req = urllib.request.Request(self.url, headers={"User-Agent": "credit-line-decisions"})
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as response:
            data = json.load(response)
        if data.get("result") != "success" or data.get("base_code") != BASE:
            raise ValueError("unexpected response from the rates service")
        rates = {code: float(data["rates"][code]) for code in CURRENCIES}
        if not all(0 < v < 1e6 for v in rates.values()):
            raise ValueError("implausible exchange rate")
        return rates, datetime.fromtimestamp(int(data["time_last_update_unix"]), timezone.utc)

    def _refresh(self):
        if not self.live or time.time() < self._next_check:
            return
        with self._lock:
            if time.time() < self._next_check:
                return
            try:
                self._rates, self._as_of = self._fetch()
                self._next_check = time.time() + REFRESH_SECONDS
            except (OSError, ValueError, KeyError, TypeError):
                self._next_check = time.time() + RETRY_SECONDS   # keep the last good (or built-in) rates

    def get(self, code):
        """(rate, source, as_of) for one currency, where rate is units per NT$1."""
        if code == BASE:
            return 1.0, "base", None
        self._refresh()
        if self._rates:
            return self._rates[code], "live", self._as_of
        return CURRENCIES[code].fallback_rate, "built-in", None


_NT_AMOUNT = re.compile(r"NT\$(\d+(?:,\d{3})*(?:\.\d+)?)(k?)")   # a comma only as a thousands separator


@dataclass(frozen=True)
class Display:
    """How money is shown and entered for one request."""
    currency: Currency = CURRENCIES[BASE]
    rate: float = 1.0                 # units of `currency` per NT$1
    source: str = "base"              # base, live or built-in
    as_of: datetime | None = None

    @property
    def code(self):
        return self.currency.code

    @property
    def symbol(self):
        return self.currency.symbol

    @property
    def is_base(self):
        return self.code == BASE

    def to_base(self, v):
        return v / self.rate

    def from_base(self, v):
        return v * self.rate

    def money(self, v):
        """An NT$ amount in this currency, in full: RM6,320."""
        x = self.from_base(v)
        return f"{'−' if x < 0 else ''}{self.symbol}{abs(x):,.0f}"

    def compact(self, v):
        """An NT$ amount in this currency, short: NT$30k, RM3.8k, US$906."""
        x = self.from_base(v)
        sign, x = ("−" if x < 0 else ""), abs(x)
        if x < 1000:
            text = f"{x:,.0f}"
        elif x < 10_000:
            text = f"{x / 1000:.1f}k".replace(".0k", "k")
        elif x < 1_000_000:
            text = f"{x / 1000:.0f}k"
        else:
            text = f"{x / 1e6:.1f}M".replace(".0M", "M")
        return f"{sign}{self.symbol}{text}"

    def millions(self, v, digits=2):
        """An NT$ amount in this currency, in millions: −RM1.25M."""
        x = self.from_base(v)
        return f"{'−' if x < 0 else ''}{self.symbol}{abs(x) / 1e6:.{digits}f}M"

    def text(self, s):
        """Re-express the NT$ amounts inside a bin description: 'up to NT$30k' -> 'up to RM3.8k'."""
        if self.is_base:
            return s
        return _NT_AMOUNT.sub(
            lambda m: self.compact(float(m.group(1).replace(",", "")) * (1000 if m.group(2) else 1)), s)

    def rate_note(self, tr=lambda text, **values: text.format(**values)):
        """A sentence on the currency in use; `tr` translates it (the page passes its own)."""
        if self.is_base:
            return tr("Amounts are in New Taiwan dollars (NT$), the currency the model was built in.")
        when = f", {self.as_of:%d %b %Y}" if self.as_of else ""
        kind = tr("live rate" if self.source == "live" else "built-in rate: the live rate service was unavailable")
        return tr("Amounts are shown in {name} at NT$1 = {rate} ({kind}{when}). "
                  "Scoring always happens in NT$, so the currency never changes a score.",
                  name=tr(self.currency.name), rate=f"{self.symbol}{self.rate:.4f}", kind=kind, when=when)


def display_for(code, rates):
    """The Display for a currency code, falling back to NT$ for anything unknown."""
    currency = CURRENCIES.get(code, CURRENCIES[BASE])
    rate, source, as_of = rates.get(currency.code)
    return Display(currency, rate, source, as_of)
