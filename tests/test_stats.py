import pytest
from sicore.stats import *

def test_wilson_cells():
    lo, hi = wilson(34, 42); assert (round(lo, 3), round(hi, 3)) == (0.667, 0.900)
    lo, hi = wilson(6, 6); assert round(lo, 4) == 0.6097 and hi == 1.0

@pytest.mark.parametrize("k,n", [(0, 5), (3, 10), (30, 83), (83, 83)])
def test_wilson_contains_phat(k, n):
    lo, hi = wilson(k, n); assert 0 <= lo <= k / n <= hi <= 1

def test_laplace_low_n():
    assert laplace(9, 14) == 0.625 and laplace(0, 14) == 0.0625

def test_sign_test():
    assert sign_test_p(6, 6) == 0.03125 and sign_test_p(1, 6) == 0.21875

def test_bh_example():
    p = [0.001, 0.008, 0.039, 0.041, 0.042, 0.06, 0.074, 0.205, 0.212, 0.216]
    assert bh_reject(p, 0.05) == [True, True] + [False] * 8
    q = bh_adjust(p); assert all(a <= b + 1e-12 for a, b in zip(q, sorted(q)))

def test_chi2_band():
    assert round(chi2_ppf(.025, 6), 3) == 1.237 and round(chi2_ppf(.975, 6), 3) == 14.449

def test_brier_decomposition_identity():
    probs = [0.2, 0.2, 0.7, 0.7, 0.7, 0.9]; out = [0, 1, 1, 1, 0, 1]
    d = brier_murphy(probs, out)
    assert d["reliability"] - d["resolution"] + d["uncertainty"] == pytest.approx(d["brier"], abs=1e-12)

def test_fisher_known():
    assert fisher_exact_two_sided(3, 1, 1, 3) == pytest.approx(0.4857142857, abs=1e-9)

def test_kappa_perfect():
    assert cohen_kappa(list("aabb"), list("aabb")) == 1.0
