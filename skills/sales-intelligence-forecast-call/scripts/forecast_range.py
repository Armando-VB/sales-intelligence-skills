#!/usr/bin/env python3
"""Exact outcome distribution for the open deals (Bernoulli convolution, independence).

Reproduces the worked Q3 week 7 example (reference-class run and
size-advantage sensitivity). Amounts are integers in the input unit ($k).

Usage: python forecast_range.py --input fixture.json [--what-if D07=S4]
                                [--cost-ratio 2] [--target 4200]
Not implemented yet (see README status): --param-uncertainty, --common-shock,
--calibration-table.
"""
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # vendored layout: sicore/ sits next to the scripts
for p in (os.path.join(HERE, "..", "..", "..", "shared", "scripts"), os.path.join(HERE, "..", "..", "..", "shared"),
          HERE, os.path.join(HERE, ".."), os.path.join(HERE, "..", "references")):
    sys.path.insert(0, p)
from reference_class import assign  # noqa: E402
from sicore.stats import quantile_from_pmf  # noqa: E402


def convolve(deals):
    """deals: list of (amount:int, p:float) -> dict total -> prob."""
    pmf = {0: 1.0}
    for amt, p in deals:
        nxt = {}
        for t, pr in pmf.items():
            nxt[t] = nxt.get(t, 0.0) + pr * (1 - p)
            nxt[t + amt] = nxt.get(t + amt, 0.0) + pr * p
        pmf = nxt
    return pmf


def summarise(deals, closed, target, cost_ratio=None):
    pmf = convolve(deals)
    xs = sorted(pmf)
    ps = [pmf[x] for x in xs]
    ev = sum(a * p for a, p in deals)
    var = sum(a * a * p * (1 - p) for a, p in deals)
    q = lambda f: closed + quantile_from_pmf(xs, ps, f)
    tail = lambda thr: sum(pr for x, pr in pmf.items() if closed + x >= thr - 1e-9)
    out = {"ev_open": ev, "ev_total": closed + ev, "sd": var ** 0.5,
           "p10": q(0.10), "p50": q(0.50), "p90": q(0.90),
           "p_ge_target": tail(target), "mass": sum(ps)}
    if cost_ratio:  # cost of calling too high / too low; critical fractile cu/(cu+co)
        out["loss_call"] = q(1 / (1 + cost_ratio))
        out["loss_fractile"] = 1 / (1 + cost_ratio)
    return out, pmf


def concentration(deals_ids, deals, pmf_var_total):
    ev = [(i, a * p) for i, (a, p) in zip(deals_ids, deals)]
    tot = sum(v for _, v in ev)
    top = sorted(ev, key=lambda t: -t[1])[:3]
    return {"top3": [i for i, _ in top], "top3_share": sum(v for _, v in top) / tot,
            "variance_share": {i: a * a * p * (1 - p) / pmf_var_total for i, (a, p) in zip(deals_ids, deals)}}


def run(data, what_if=None, cost_ratio=None, target=None):
    target = target or data["target"]
    closed = data["closed_to_date"]
    res = {}
    for name, key in (("reference_class", "p_count"), ("size_sensitivity", "p_dollar")):
        rows = assign(data, what_if)
        deals = [(r["amount"], r[key]) for r in rows]
        s, pmf = summarise(deals, closed, target, cost_ratio)
        s["p_ge_3470"] = sum(pr for x, pr in pmf.items() if closed + x >= 3470)
        var = s["sd"] ** 2
        s["concentration"] = concentration([r["deal_id"] for r in rows], deals, var)
        res[name] = s
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--what-if", action="append", default=[])
    ap.add_argument("--cost-ratio", type=float)
    ap.add_argument("--target", type=float)
    a = ap.parse_args()
    data = json.load(open(a.input))
    ov = dict(w.split("=") for w in a.what_if)
    res = run(data, ov, a.cost_ratio, a.target)
    print(json.dumps({"inputs": {"mode": "summary"}, "results": res,
                      "assumptions": {"independence": True, "method": "exact convolution"},
                      "warnings": ["deal outcomes assumed independent"], "version": "0.1.0"}, indent=2))


if __name__ == "__main__":
    main()
