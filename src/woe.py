"""Monotonic binning with Weight of Evidence (WOE) and Information Value (IV).

This is the binning step behind a traditional bank scorecard, written from scratch
so every rule is visible:
  1. start from fine bins (quantiles, or one bin per value for discrete features)
  2. merge bins that hold less than `min_bin_frac` of customers
  3. merge neighbours until the default rate moves in one direction only
     (so "more late payments" can never earn more points)
  4. merge the most similar neighbours until at most `max_bins` remain

WOE is defined as ln(share of goods / share of bads): higher WOE means safer.
"""
import numpy as np
from scipy.stats import spearmanr


class MonotonicBinner:
    def __init__(self, max_bins=6, min_bin_frac=0.05, n_init=20, smoothing=0.5):
        self.max_bins = max_bins
        self.min_bin_frac = min_bin_frac
        self.n_init = n_init
        self.smoothing = smoothing

    # ---- helpers -------------------------------------------------------
    @staticmethod
    def _assign(x, cuts):
        # bin i covers (cuts[i-1], cuts[i]]
        return np.digitize(x, cuts, right=True)

    def _stats(self, x, y, cuts):
        idx = self._assign(x, cuts)
        k = len(cuts) + 1
        n = np.bincount(idx, minlength=k).astype(float)
        bad = np.bincount(idx, weights=y, minlength=k).astype(float)
        rate = np.divide(bad, n, out=np.zeros_like(bad), where=n > 0)
        return n, bad, rate

    @staticmethod
    def _merge(cuts, i):
        """Merge bin i with bin i + 1 by removing the cut between them."""
        return np.delete(cuts, i)

    # ---- fit -----------------------------------------------------------
    def fit(self, x, y):
        x = np.asarray(x, dtype=float)
        y = np.asarray(y, dtype=float)
        uniq = np.unique(x)
        if len(uniq) <= self.n_init:
            cuts = uniq[:-1]
        else:
            q = np.quantile(x, np.linspace(0, 1, self.n_init + 1)[1:-1])
            cuts = np.unique(q)
            cuts = cuts[cuts < uniq[-1]]
        cuts = np.asarray(cuts, dtype=float)

        n_total = len(x)
        # direction of risk: +1 if default rate rises with x
        rho = spearmanr(x, y).statistic
        self.direction = 1 if (np.isnan(rho) or rho >= 0) else -1

        # 1. small bins
        while len(cuts) > 0:
            n, bad, rate = self._stats(x, y, cuts)
            i = int(np.argmin(n))
            if n[i] >= self.min_bin_frac * n_total:
                break
            if i == 0:
                cuts = self._merge(cuts, 0)
            elif i == len(n) - 1:
                cuts = self._merge(cuts, i - 1)
            else:
                left_gap = abs(rate[i] - rate[i - 1])
                right_gap = abs(rate[i] - rate[i + 1])
                cuts = self._merge(cuts, i - 1 if left_gap <= right_gap else i)

        # 2. monotonic default rate
        while len(cuts) > 0:
            n, bad, rate = self._stats(x, y, cuts)
            diffs = np.diff(rate) * self.direction
            bad_pairs = np.where(diffs < 0)[0]
            if len(bad_pairs) == 0:
                break
            i = bad_pairs[np.argmin(np.abs(diffs[bad_pairs]))]
            cuts = self._merge(cuts, i)

        # 3. cap the number of bins
        while len(cuts) + 1 > self.max_bins:
            n, bad, rate = self._stats(x, y, cuts)
            i = int(np.argmin(np.abs(np.diff(rate))))
            cuts = self._merge(cuts, i)

        self.cuts_ = cuts
        n, bad, rate = self._stats(x, y, cuts)
        good = n - bad
        s = self.smoothing
        k = len(n)
        dist_good = (good + s) / (good.sum() + s * k)
        dist_bad = (bad + s) / (bad.sum() + s * k)
        self.woe_ = np.log(dist_good / dist_bad)
        self.iv_ = float(np.sum((dist_good - dist_bad) * self.woe_))
        self.n_, self.bad_, self.rate_ = n, bad, rate
        self.x_min_, self.x_max_ = float(x.min()), float(x.max())
        return self

    # ---- use -----------------------------------------------------------
    def bin_index(self, x):
        return self._assign(np.asarray(x, dtype=float), self.cuts_)

    def transform(self, x):
        return self.woe_[self.bin_index(x)]

    def edges(self):
        """(lower, upper] edges for every bin, with infinities at the ends."""
        e = np.concatenate([[-np.inf], self.cuts_, [np.inf]])
        return list(zip(e[:-1], e[1:]))
