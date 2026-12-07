#!/usr/bin/env python3
"""Stress-test the commit list: expected value under three named bases.

Bases: reference-class rates, size-advantage (dollar-weighted) rates, and historical
commit realisation (dollar-weighted). Usage: commit_check.py --input fixture.json
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # vendored layout: sicore/ sits next to the scripts
for p in (
    os.path.join(HERE, "..", "..", "..", "shared", "scripts"),
    os.path.join(HERE, "..", "..", "..", "shared"),
):
    sys.path.insert(0, p)

from reference_class import assign  # noqa: E402
from sicore import VERSION  # noqa: E402
from sicore.io import InputValidationError, load_json_input, require_deal_fields, run_cli  # noqa: E402


def compute(data, warnings_out=None):
    for req in ("deals", "classes"):
        if req not in data or data[req] is None:
            raise InputValidationError("missing required fields", missing=[req])
    require_deal_fields(data["deals"], ("id", "stage", "amount", "category"))

    warnings = warnings_out if warnings_out is not None else []
    rows = {r["deal_id"]: r for r in assign(data, warnings_out=warnings)}
    commit = [d for d in data["deals"] if d["category"] == "commit"]
    total = sum(d["amount"] for d in commit)
    scored_commit = [d for d in commit if rows[d["id"]]["p_count"] is not None]
    unscored_commit = [d for d in commit if rows[d["id"]]["p_count"] is None]
    unscored_amt = sum(d["amount"] for d in unscored_commit)
    if unscored_commit:
        warnings.append(f"{len(unscored_commit)} committed deal(s) unscored and excluded from commit EV")

    pl = data.get("pooled")
    if pl and pl.get("commit_value", 0) > 0 and "commit_realised" in pl:
        real = pl["commit_realised"] / pl["commit_value"]
        ev_real = total * real
    else:
        real = None
        ev_real = None
        warnings.append("pooled commit history absent; ev_realisation is null")

    return {
        "total": total,
        "n": len(commit),
        "unscored_commit_amount": unscored_amt,
        "ev_reference": sum(d["amount"] * rows[d["id"]]["p_count"] for d in scored_commit),
        "ev_sensitivity": sum(d["amount"] * rows[d["id"]]["p_dollar"] for d in scored_commit),
        "ev_realisation": ev_real,
        "realisation_rate": real,
    }


def main():
    ap = argparse.ArgumentParser(description="Stress-test committed deals against historical realisation.")
    ap.add_argument("--input", required=True, help="JSON input file")
    args = ap.parse_args()
    data = load_json_input(args.input, required=["deals", "classes"])
    warnings = []
    res = compute(data, warnings_out=warnings)
    print(json.dumps({"results": res, "warnings": list(dict.fromkeys(warnings)), "version": VERSION}, indent=2))


if __name__ == "__main__":
    run_cli(main)
