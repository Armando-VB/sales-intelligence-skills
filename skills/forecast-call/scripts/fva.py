#!/usr/bin/env python3
"""MAPE, forecast value added, signed bias and sign tests for forecast levels.

FVA of a step = MAPE(previous step) - MAPE(this step), in percentage points.
Usage: fva.py --input fixture.json   (uses history.actual and history.<level>)
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # vendored layout: sicore/ sits next to the scripts
sys.path.insert(0, os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, "..", "..", "shared"))
from sicore.stats import mape, mean_signed_pct_error, sign_test_p  # noqa: E402

LEVELS = ["naive", "model", "rep", "manager"]


def compute(h):
    a = h["actual"]
    lv = {k: {"mape": mape(a, h[k]), "bias": mean_signed_pct_error(a, h[k]),
              "over": sum(f > x for x, f in zip(a, h[k])), "n": len(a)} for k in LEVELS if k in h}
    fva, prev = {}, None
    for k in LEVELS:
        if k in lv and prev:
            fva[k] = {"delta": lv[prev]["mape"] - lv[k]["mape"]}
        prev = k if k in lv else prev
    sign = {k: {"p": sign_test_p(v["over"], v["n"]), "over": v["over"]} for k, v in lv.items()}
    beats = lambda x, y: sum(abs(p - t) < abs(q - t) for t, p, q in zip(a, h[x], h[y]))
    sign["model_beats_naive"] = {"wins": beats("model", "naive"), "p": sign_test_p(beats("model", "naive"), len(a))}
    sign["manager_beats_model"] = {"wins": beats("manager", "model"), "p": sign_test_p(beats("manager", "model"), len(a))}
    return {"levels": lv, "fva": fva, "sign_test": sign}


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--input", required=True)
    print(json.dumps({"results": compute(json.load(open(ap.parse_args().input))["history"]), "version": "0.1.0"}, indent=2))
