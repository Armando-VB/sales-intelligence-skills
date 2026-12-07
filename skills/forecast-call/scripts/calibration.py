#!/usr/bin/env python3
"""Two-sided interval backtest: P10-P90 coverage (Wilson CI) and dispersion T = sum z^2
against the chi-square(n) 95% band, plus the mean-error (bias) screen.
Usage: calibration.py --input fixture.json (uses history.backtest_*)."""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # vendored layout: sicore/ sits next to the scripts
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared"))
from sicore.stats import wilson, chi2_ppf, t_ppf_975  # noqa: E402


def compute(h):
    a, ev, sd = h["actual"], h["backtest_ev"], h["backtest_sd"]
    n = len(a)
    k = sum(lo <= x <= hi for x, lo, hi in zip(a, h["backtest_p10"], h["backtest_p90"]))
    cl, cu = wilson(k, n)
    T = sum(((x - e) / s) ** 2 for x, e, s in zip(a, ev, sd))
    errs = [x - e for x, e in zip(a, ev)]
    m = sum(errs) / n
    sdv = (sum((e - m) ** 2 for e in errs) / (n - 1)) ** 0.5
    half = t_ppf_975(n - 1) * sdv / n ** 0.5
    return {"inside": k, "n": n, "coverage_lo": cl, "coverage_hi": cu, "t": T,
            "chi2_lo": chi2_ppf(0.025, n), "chi2_hi": chi2_ppf(0.975, n), "scale": (T / n) ** 0.5,
            "bias_mean": m, "bias_lo": m - half, "bias_hi": m + half}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--input", required=True)
    print(json.dumps({"results": compute(json.load(open(ap.parse_args().input))["history"]), "version": "0.1.0"}, indent=2))
