#!/usr/bin/env python3
"""Two-sided interval backtest: P10-P90 coverage (Wilson CI) and dispersion T = sum z^2
against the chi-square(n) 95% band, plus the mean-error (bias) screen.
Usage: calibration.py --input fixture.json (uses history.backtest_*)."""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # vendored layout: sicore/ sits next to the scripts
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "shared"))

from sicore import VERSION  # noqa: E402
from sicore.io import InputValidationError, load_json_input, run_cli  # noqa: E402
from sicore.stats import chi2_ppf, t_ppf_975, wilson  # noqa: E402

REQ_HISTORY = ("actual", "backtest_ev", "backtest_sd", "backtest_p10", "backtest_p90")


def compute(h):
    if not isinstance(h, dict):
        raise InputValidationError("history must be an object", missing=["history"])
    missing = [f"history.{k}" for k in REQ_HISTORY if k not in h or h[k] is None]
    if missing:
        raise InputValidationError("missing required history fields", missing=missing)

    a, ev, sd = h["actual"], h["backtest_ev"], h["backtest_sd"]
    p10, p90 = h["backtest_p10"], h["backtest_p90"]
    n = len(a)
    if n < 2:
        raise InputValidationError("calibration backtest requires at least 2 historical periods (n >= 2)")
    if any(len(seq) != n for seq in (ev, sd, p10, p90)):
        raise InputValidationError("all history backtest arrays must have equal length")
    if any(s <= 0 for s in sd):
        raise InputValidationError("history.backtest_sd values must be > 0")

    k = sum(lo <= x <= hi for x, lo, hi in zip(a, p10, p90))
    cl, cu = wilson(k, n)
    T = sum(((x - e) / s) ** 2 for x, e, s in zip(a, ev, sd))
    errs = [x - e for x, e in zip(a, ev)]
    m = sum(errs) / n
    sdv = (sum((e - m) ** 2 for e in errs) / (n - 1)) ** 0.5
    half = t_ppf_975(n - 1) * sdv / n ** 0.5
    return {
        "inside": k,
        "n": n,
        "coverage_lo": cl,
        "coverage_hi": cu,
        "t": T,
        "chi2_lo": chi2_ppf(0.025, n),
        "chi2_hi": chi2_ppf(0.975, n),
        "scale": (T / n) ** 0.5,
        "bias_mean": m,
        "bias_lo": m - half,
        "bias_hi": m + half,
    }


def main():
    ap = argparse.ArgumentParser(description="Two-sided interval backtest and bias screen.")
    ap.add_argument("--input", required=True, help="JSON input file containing history")
    args = ap.parse_args()
    data = load_json_input(args.input, required=["history"])
    print(json.dumps({"results": compute(data["history"]), "version": VERSION}, indent=2))


if __name__ == "__main__":
    run_cli(main)
