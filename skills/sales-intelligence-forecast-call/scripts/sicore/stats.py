"""Pure-Python statistics (no third-party dependencies).

Every function is a standard method (grade M in the evidence ladder) and is
covered by tests/test_stats.py.
"""
from __future__ import annotations
import math
from typing import Iterable, Sequence

Z95 = 1.959963984540054


def wilson(k: int, n: int, z: float = Z95) -> tuple[float, float]:
    """Wilson score interval for a binomial proportion (Wilson, 1927)."""
    if n <= 0:
        raise ValueError("n must be positive")
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def laplace(k: int, n: int) -> float:
    """Laplace posterior mean (k+1)/(n+2), used for low-n tiers."""
    return (k + 1) / (n + 2)


def binom_pmf(k: int, n: int, p: float) -> float:
    return math.comb(n, k) * p**k * (1 - p) ** (n - k)


def sign_test_p(successes: int, n: int) -> float:
    """Two-sided exact sign test against p = 0.5."""
    if n <= 0:
        raise ValueError("n must be positive")
    k = max(successes, n - successes)
    tail = sum(math.comb(n, i) for i in range(k, n + 1)) / 2**n
    return min(1.0, 2 * tail)


def bh_reject(pvals: Sequence[float], q: float = 0.05) -> list[bool]:
    """Benjamini-Hochberg (1995) step-up; returns reject flags in input order."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    cut = -1
    for rank, i in enumerate(order, 1):
        if pvals[i] <= q * rank / m:
            cut = rank
    out = [False] * m
    for rank, i in enumerate(order, 1):
        if rank <= cut:
            out[i] = True
    return out


def bh_adjust(pvals: Sequence[float]) -> list[float]:
    """BH-adjusted q-values, in input order."""
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i], reverse=True)
    out = [0.0] * m
    prev = 1.0
    for idx, i in enumerate(order):
        rank = m - idx
        prev = min(prev, pvals[i] * m / rank)
        out[i] = prev
    return out


def quantile_from_pmf(support: Sequence[float], probs: Sequence[float], q: float) -> float:
    """Smallest support value x with P(X <= x) >= q (support sorted ascending)."""
    c = 0.0
    for x, p in zip(support, probs):
        c += p
        if c >= q - 1e-12:
            return x
    return support[-1]


def mape(actual: Sequence[float], forecast: Sequence[float]) -> float:
    return 100 * sum(abs(f - a) / a for a, f in zip(actual, forecast)) / len(actual)


def mean_signed_pct_error(actual: Sequence[float], forecast: Sequence[float]) -> float:
    return 100 * sum((f - a) / a for a, f in zip(actual, forecast)) / len(actual)


def brier(probs: Sequence[float], outcomes: Sequence[int]) -> float:
    return sum((p - o) ** 2 for p, o in zip(probs, outcomes)) / len(probs)


def brier_murphy(probs: Sequence[float], outcomes: Sequence[int]) -> dict:
    """Murphy decomposition over groups of identical forecast values.

    brier = reliability - resolution + uncertainty (exact when forecasts take
    a finite set of values, which is how it is applied here).
    """
    n = len(probs)
    obar = sum(outcomes) / n
    groups: dict[float, list[int]] = {}
    for p, o in zip(probs, outcomes):
        groups.setdefault(p, []).append(o)
    rel = sum(len(v) * (p - sum(v) / len(v)) ** 2 for p, v in groups.items()) / n
    res = sum(len(v) * (sum(v) / len(v) - obar) ** 2 for v in groups.values()) / n
    unc = obar * (1 - obar)
    return {"brier": brier(probs, outcomes), "reliability": rel, "resolution": res, "uncertainty": unc}


# --- chi-square quantiles (Wilson-Hilferty start + Newton on the exact cdf) ---

def _gammainc_lower_reg(a: float, x: float) -> float:
    if x <= 0:
        return 0.0
    if x < a + 1:
        s, term, n = 1.0 / a, 1.0 / a, 0
        while abs(term) > 1e-15 * abs(s):
            n += 1
            term *= x / (a + n)
            s += term
        return s * math.exp(-x + a * math.log(x) - math.lgamma(a))
    b = x + 1 - a
    c = 1e300
    d = 1 / b
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-15:
            break
    return 1 - h * math.exp(-x + a * math.log(x) - math.lgamma(a))


def chi2_cdf(x: float, df: int) -> float:
    return _gammainc_lower_reg(df / 2, x / 2)


def chi2_ppf(p: float, df: int) -> float:
    lo, hi = 0.0, max(10.0, 10.0 * df)
    while chi2_cdf(hi, df) < p:
        hi *= 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if chi2_cdf(mid, df) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def t_ppf_975(df: int) -> float:
    """Two-sided 95% Student t critical value (full table 1-30, Cornish-Fisher beyond)."""
    if df < 1:
        raise ValueError("df must be >= 1")
    table = {
        1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571,
        6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131,
        16: 2.120, 17: 2.110, 18: 2.101, 19: 2.093, 20: 2.086,
        21: 2.080, 22: 2.074, 23: 2.069, 24: 2.064, 25: 2.060,
        26: 2.056, 27: 2.052, 28: 2.048, 29: 2.045, 30: 2.042,
    }
    if df <= 30:
        return table[int(df)]  # conservative round-down for any non-integer df
    z = Z95
    return z + (z**3 + z) / (4 * df) + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * df * df)


def fisher_exact_two_sided(a: int, b: int, c: int, d: int) -> float:
    """Fisher exact test on [[a,b],[c,d]] (two-sided, sum of tables <= observed prob)."""
    r1, r2, c1, n = a + b, c + d, a + c, a + b + c + d
    def pm(x):
        return math.comb(r1, x) * math.comb(r2, c1 - x) / math.comb(n, c1)
    p0 = pm(a)
    lo, hi = max(0, c1 - r2), min(r1, c1)
    return min(1.0, sum(pm(x) for x in range(lo, hi + 1) if pm(x) <= p0 * (1 + 1e-9)))


def cohen_kappa(r1: Sequence, r2: Sequence) -> float:
    n = len(r1)
    cats = set(r1) | set(r2)
    po = sum(a == b for a, b in zip(r1, r2)) / n
    pe = sum((sum(a == c for a in r1) / n) * (sum(b == c for b in r2) / n) for c in cats)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def first_differences(xs: Sequence[float]) -> list[float]:
    return [b - a for a, b in zip(xs, xs[1:])]
