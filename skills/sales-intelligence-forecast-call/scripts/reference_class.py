#!/usr/bin/env python3
"""Assign each open deal to a reference class and a per-deal win probability.

Classes are a partition (rule R11): a stage is split into "pushed >= N" and its
complement only when BOTH cells have n >= split_min_n; otherwise the whole stage
is used. Two rates are reported per class (rule R12): count-based (the per-deal
probability) and dollar-weighted (size-advantage sensitivity only).

Usage: python reference_class.py --input fixture.json [--what-if D07=S4]
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # vendored layout: sicore/ sits next to the scripts
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
try:
    from sicore.stats import wilson, laplace
except ImportError:  # running from the repo root layout
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "shared"))
    from sicore.stats import wilson, laplace

UNSCORED_N = 10   # X: below this a class is not scored
LOW_N = 30        # X: 10 <= n < 30 is low-n (Laplace)


def class_key(stage, pushes, classes, split_min_n, push_threshold):
    hi, lo = f"{stage}|>={push_threshold}", f"{stage}|<{push_threshold}"
    if hi in classes and lo in classes and classes[hi]["n"] >= split_min_n and classes[lo]["n"] >= split_min_n:
        return hi if pushes >= push_threshold else lo
    return stage


def rate(cell):
    k, n = cell["won"], cell["n"]
    if n < UNSCORED_N:
        return {"tier": "unscored", "n": n, "p": None}
    lo, hi = wilson(k, n)
    if n < LOW_N:
        return {"tier": "low-n", "n": n, "p": laplace(k, n), "lo": lo, "hi": hi}
    return {"tier": "scored", "n": n, "p": k / n, "lo": lo, "hi": hi}


def assign(data, overrides=None):
    overrides = overrides or {}
    out, whole_dollar = [], {}
    for d in data["deals"]:
        stage = overrides.get(d["id"], d["stage"])
        pushes = d["pushes"]
        key = class_key(stage, pushes, data["classes"], data.get("split_min_n", 30), data.get("push_threshold", 2))
        cell = data["classes"][key]
        r = rate(cell)
        dr = cell.get("dollar_rate")
        out.append({"deal_id": d["id"], "amount": d["amount"], "class": key, "tier": r["tier"],
                    "p_count": r["p"], "p_dollar": dr if dr is not None else r["p"],
                    "ci": [r.get("lo"), r.get("hi")]})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--what-if", action="append", default=[], help="DEAL=STAGE")
    a = ap.parse_args()
    data = json.load(open(a.input))
    ov = dict(w.split("=") for w in a.what_if)
    res = assign(data, ov)
    print(json.dumps({"inputs": {"mode": "summary", "deals": len(res)}, "results": {"deals": res},
                      "assumptions": {"split_min_n": data.get("split_min_n", 30)}, "warnings": [],
                      "version": "0.1.0"}, indent=2))


if __name__ == "__main__":
    main()
