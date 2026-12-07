#!/usr/bin/env python3
"""Stress-test the commit list: expected value under three named bases.

Bases: reference-class rates, size-advantage (dollar-weighted) rates, and historical
commit realisation (dollar-weighted). Usage: commit_check.py --input fixture.json
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # vendored layout: sicore/ sits next to the scripts
for p in (os.path.join(HERE, "..", "..", "..", "shared", "scripts"), os.path.join(HERE, "..", "..", "..", "shared")):
    sys.path.insert(0, p)
from reference_class import assign  # noqa: E402


def compute(data):
    rows = {r["deal_id"]: r for r in assign(data)}
    commit = [d for d in data["deals"] if d["category"] == "commit"]
    total = sum(d["amount"] for d in commit)
    pl = data["pooled"]
    real = pl["commit_realised"] / pl["commit_value"]
    return {"total": total, "n": len(commit),
            "ev_reference": sum(d["amount"] * rows[d["id"]]["p_count"] for d in commit),
            "ev_sensitivity": sum(d["amount"] * rows[d["id"]]["p_dollar"] for d in commit),
            "ev_realisation": total * real, "realisation_rate": real}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--input", required=True)
    print(json.dumps({"results": compute(json.load(open(ap.parse_args().input))), "version": "0.1.0"}, indent=2))
