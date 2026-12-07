#!/usr/bin/env python3
"""Pipeline coverage on the same reference classes sales-intelligence-forecast-call uses.

Raw = pipeline / gap. Required at this pipeline's own stage mix = pipeline / expected
yield. The pooled historical-mix figure is context only. Usage: coverage.py --input f.json
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
from reference_class import assign  # noqa: E402


def compute(data):
    rows = assign(data)
    pipeline = sum(r["amount"] for r in rows)
    gap = data["target"] - data["closed_to_date"]
    out = {"pipeline": pipeline, "gap": gap, "raw": pipeline / gap}
    for name, key in (("reference_class", "p_count"), ("size_sensitivity", "p_dollar")):
        y = sum(r["amount"] * r[key] for r in rows)
        out[name] = {"expected_yield": y, "required_at_mix": pipeline / y, "needed_at_mix": gap * pipeline / y}
    pl = data.get("pooled")
    if pl:
        req = 1 / (pl["won_share_of_pipeline"] * (1 - pl["slip_rate"]))
        out["pooled_context"] = {"required": req, "needed": gap * req, "expected_yield": pipeline / req}
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--input", required=True)
    print(json.dumps({"results": compute(json.load(open(ap.parse_args().input))), "version": "0.1.0"}, indent=2))
