#!/usr/bin/env python3
"""Assign each open deal to a reference class and a per-deal win probability.

Classes are a partition (mutually exclusive, collectively exhaustive): a stage is
split into "pushed >= N" and its complement only when BOTH cells have n >= split_min_n;
otherwise the whole stage is used. Reference classes are never pooled across opp_type.

Usage: python reference_class.py --input fixture.json [--what-if D07=S4]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # vendored layout: sicore/ sits next to the scripts
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "shared"))

from sicore.io import InputValidationError, load_json_input, require_deal_fields, run_cli  # noqa: E402
from sicore.stats import laplace, wilson  # noqa: E402

UNSCORED_N = 10   # X: below this a class is not scored
LOW_N = 30        # X: 10 <= n < 30 is low-n (Laplace)


def _has_typed_classes(classes):
    """Return True if any class key uses '<opp_type>|<stage>[|<push>]' naming."""
    for k in classes:
        parts = k.split("|")
        if len(parts) >= 2 and not parts[1].startswith(("<", ">=")):
            return True
    return False


def class_key(base_stage, pushes, classes, split_min_n, push_threshold):
    """Return the split key when pushes is given and both sibling cells meet split_min_n."""
    if pushes is None:
        return base_stage
    hi, lo = f"{base_stage}|>={push_threshold}", f"{base_stage}|<{push_threshold}"
    if hi in classes and lo in classes and classes[hi]["n"] >= split_min_n and classes[lo]["n"] >= split_min_n:
        return hi if pushes >= push_threshold else lo
    return base_stage


def rate(cell):
    k, n = cell["won"], cell["n"]
    if n < UNSCORED_N:
        return {"tier": "unscored", "n": n, "p": None}
    lo, hi = wilson(k, n)
    if n < LOW_N:
        return {"tier": "low-n", "n": n, "p": laplace(k, n), "lo": lo, "hi": hi}
    return {"tier": "scored", "n": n, "p": k / n, "lo": lo, "hi": hi}


def assign(data, overrides=None, warnings_out=None):
    overrides = overrides or {}
    if not isinstance(data, dict):
        raise InputValidationError("input root must be an object")
    missing = [k for k in ("deals", "classes") if k not in data or data[k] is None]
    if missing:
        raise InputValidationError("missing required fields", missing=missing)
    deals = require_deal_fields(data["deals"], ("id", "stage", "amount"))
    classes = data["classes"]
    if not isinstance(classes, dict):
        raise InputValidationError("classes must be an object", missing=["classes"])

    typed = _has_typed_classes(classes)
    opp_types = {d.get("opp_type", "new_business") for d in deals}
    if len(opp_types) > 1 and not typed:
        raise InputValidationError(
            "cannot pool opp_type values with flat untyped classes; provide '<opp_type>|<stage>' keys"
        )

    split_min_n = data.get("split_min_n", 30)
    push_threshold = data.get("push_threshold", 2)
    out = []
    warned_pushes = False
    for d in deals:
        opp_type = d.get("opp_type", "new_business")
        stage = overrides.get(d["id"], d["stage"])
        base_stage = f"{opp_type}|{stage}" if (typed or f"{opp_type}|{stage}" in classes) else stage
        pushes = d.get("pushes", d.get("push_count"))
        if pushes is None and warnings_out is not None and not warned_pushes:
            warnings_out.append("one or more deals missing pushes; used whole-stage class without push split")
            warned_pushes = True

        key = class_key(base_stage, pushes, classes, split_min_n, push_threshold)
        if key not in classes:
            if warnings_out is not None:
                warnings_out.append(f"deal {d['id']} class '{key}' not in classes; marked unscored")
            out.append({
                "deal_id": d["id"],
                "opp_type": opp_type,
                "amount": d["amount"],
                "class": key,
                "tier": "unscored",
                "p_count": None,
                "p_dollar": None,
                "ci": [None, None],
            })
            continue

        cell = classes[key]
        r = rate(cell)
        dr = cell.get("dollar_rate")
        p_dollar = None if r["p"] is None else (dr if dr is not None else r["p"])
        out.append({
            "deal_id": d["id"],
            "opp_type": opp_type,
            "amount": d["amount"],
            "class": key,
            "tier": r["tier"],
            "p_count": r["p"],
            "p_dollar": p_dollar,
            "ci": [r.get("lo"), r.get("hi")],
        })
    return out


def _parse_what_if(items):
    ov = {}
    for w in items:
        if "=" not in w:
            raise InputValidationError(f"invalid --what-if '{w}'; expected DEAL=STAGE")
        k, v = w.split("=", 1)
        ov[k] = v
    return ov


def main():
    ap = argparse.ArgumentParser(description="Assign each open deal to a reference class.")
    ap.add_argument("--input", required=True, help="JSON input file")
    ap.add_argument("--what-if", action="append", default=[], help="DEAL=STAGE")
    a = ap.parse_args()
    data = load_json_input(a.input, required=["deals", "classes"])
    warnings = []
    res = assign(data, _parse_what_if(a.what_if), warnings_out=warnings)
    print(json.dumps({
        "inputs": {"mode": "summary", "deals": len(res)},
        "results": {"deals": res},
        "assumptions": {"split_min_n": data.get("split_min_n", 30)},
        "warnings": warnings,
        "version": "0.1.0",
    }, indent=2))


if __name__ == "__main__":
    run_cli(main)
