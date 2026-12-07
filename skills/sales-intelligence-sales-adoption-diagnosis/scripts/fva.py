#!/usr/bin/env python3
"""MAPE, forecast value added, signed bias and sign tests for forecast levels.

FVA of a step = MAPE(previous step) - MAPE(this step), in percentage points.
Usage: fva.py --input fixture.json   (uses history.actual and history.<level>)
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # vendored layout: sicore/ sits next to the scripts
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "shared"))

from sicore import VERSION  # noqa: E402
from sicore.io import InputValidationError, load_json_input, run_cli  # noqa: E402
from sicore.stats import mape, mean_signed_pct_error, sign_test_p  # noqa: E402

LEVELS = ["naive", "model", "rep", "manager"]


def compute(h):
    if not isinstance(h, dict) or "actual" not in h or not h["actual"]:
        raise InputValidationError("missing required history.actual series", missing=["history.actual"])
    a = h["actual"]
    if any(x == 0 for x in a):
        raise InputValidationError("history.actual values must be non-zero for MAPE")
    present_levels = [k for k in LEVELS if k in h and h[k] is not None]
    for k in present_levels:
        if len(h[k]) != len(a):
            raise InputValidationError(f"history.{k} length ({len(h[k])}) does not match history.actual ({len(a)})")

    lv = {
        k: {
            "mape": mape(a, h[k]),
            "bias": mean_signed_pct_error(a, h[k]),
            "over": sum(f > x for x, f in zip(a, h[k])),
            "n": len(a),
        }
        for k in present_levels
    }
    fva, prev = {}, None
    for k in LEVELS:
        if k in lv and prev:
            fva[k] = {"delta": lv[prev]["mape"] - lv[k]["mape"]}
        prev = k if k in lv else prev
    sign = {k: {"p": sign_test_p(v["over"], v["n"]), "over": v["over"]} for k, v in lv.items()}
    beats = lambda x, y: sum(abs(p - t) < abs(q - t) for t, p, q in zip(a, h[x], h[y]))
    if "model" in lv and "naive" in lv:
        w = beats("model", "naive")
        sign["model_beats_naive"] = {"wins": w, "p": sign_test_p(w, len(a))}
    if "manager" in lv and "model" in lv:
        w = beats("manager", "model")
        sign["manager_beats_model"] = {"wins": w, "p": sign_test_p(w, len(a))}
    return {"levels": lv, "fva": fva, "sign_test": sign}


def main():
    ap = argparse.ArgumentParser(description="Compute MAPE, FVA, bias, and sign tests.")
    ap.add_argument("--input", required=True, help="JSON input file containing history")
    args = ap.parse_args()
    data = load_json_input(args.input, required=["history"])
    print(json.dumps({"results": compute(data["history"]), "version": VERSION}, indent=2))


if __name__ == "__main__":
    run_cli(main)
