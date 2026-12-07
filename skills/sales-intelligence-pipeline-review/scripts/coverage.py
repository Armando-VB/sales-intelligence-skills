#!/usr/bin/env python3
"""Pipeline coverage on the same reference classes sales-intelligence-forecast-call uses.

Raw = pipeline / gap. Required at this pipeline's own stage mix = pipeline / expected
yield. The pooled historical-mix figure is context only. Usage: coverage.py --input f.json
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "shared"))

from reference_class import assign  # noqa: E402
from sicore import VERSION  # noqa: E402
from sicore.io import InputValidationError, load_json_input, run_cli  # noqa: E402


def compute(data, warnings_out=None):
    for req in ("deals", "classes", "target", "closed_to_date"):
        if req not in data or data[req] is None:
            raise InputValidationError("missing required fields", missing=[req])

    warnings = warnings_out if warnings_out is not None else []
    rows = assign(data, warnings_out=warnings)
    scored = [r for r in rows if r["p_count"] is not None]
    unscored = [r for r in rows if r["p_count"] is None]
    unscored_amt = sum(r["amount"] for r in unscored)
    if unscored:
        warnings.append(f"{len(unscored)} deal(s) unscored and excluded from expected yield")

    pipeline = sum(r["amount"] for r in rows)
    scored_pipeline = sum(r["amount"] for r in scored)
    gap = data["target"] - data["closed_to_date"]
    gap_closed = gap <= 0
    if gap_closed:
        warnings.append("gap closed (closed_to_date >= target); raw coverage is null")
    out = {
        "pipeline": pipeline,
        "scored_pipeline": scored_pipeline,
        "unscored_amount": unscored_amt,
        "gap": gap,
        "gap_closed": gap_closed,
        "raw": None if gap_closed else (pipeline / gap),
    }

    for name, key in (("reference_class", "p_count"), ("size_sensitivity", "p_dollar")):
        y = sum(r["amount"] * r[key] for r in scored)
        if y <= 0:
            req_mix = None
            needed_mix = None
            warnings.append(f"{name} expected_yield <= 0; required_at_mix is null")
        else:
            req_mix = scored_pipeline / y
            needed_mix = 0.0 if gap_closed else (gap * req_mix)
        out[name] = {"expected_yield": y, "required_at_mix": req_mix, "needed_at_mix": needed_mix}

    pl = data.get("pooled")
    if pl and pl.get("won_share_of_pipeline", 0) > 0 and pl.get("slip_rate", 1) < 1:
        req = 1 / (pl["won_share_of_pipeline"] * (1 - pl["slip_rate"]))
        out["pooled_context"] = {
            "required": req,
            "needed": 0.0 if gap_closed else (gap * req),
            "expected_yield": pipeline / req,
        }
    return out


def main():
    ap = argparse.ArgumentParser(description="Compute mix-adjusted pipeline coverage.")
    ap.add_argument("--input", required=True, help="JSON input file")
    args = ap.parse_args()
    data = load_json_input(args.input, required=["deals", "classes", "target", "closed_to_date"])
    warnings = []
    res = compute(data, warnings_out=warnings)
    print(json.dumps({"results": res, "warnings": list(dict.fromkeys(warnings)), "version": VERSION}, indent=2))


if __name__ == "__main__":
    run_cli(main)
