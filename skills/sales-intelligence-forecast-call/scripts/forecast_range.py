#!/usr/bin/env python3
"""Outcome distribution for open deals (exact Bernoulli convolution with Monte Carlo fallback).

Reproduces the worked Q3 week 7 example (reference-class run and
size-advantage sensitivity). Uses exact convolution when amounts are integers
and state-space work stays within --max-exact-states; otherwise falls back to
seeded Monte Carlo (--seed, --draws).

Usage: python forecast_range.py --input fixture.json [--what-if D07=S4]
                                [--cost-ratio 2] [--target 4200] [--call 3470]
                                [--method auto|exact|mc] [--seed 42] [--draws 20000]
"""
import argparse
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # vendored layout: sicore/ sits next to the scripts
for p in (
    os.path.join(HERE, "..", "..", "..", "shared", "scripts"),
    os.path.join(HERE, "..", "..", "..", "shared"),
    HERE,
    os.path.join(HERE, ".."),
    os.path.join(HERE, "..", "references"),
):
    sys.path.insert(0, p)

from reference_class import _parse_what_if, assign  # noqa: E402
from sicore import VERSION  # noqa: E402
from sicore.io import InputValidationError, load_json_input, run_cli  # noqa: E402
from sicore.stats import quantile_from_pmf  # noqa: E402


def _is_int_amount(amt):
    return isinstance(amt, int) or (isinstance(amt, float) and amt.is_integer())


def _call_label(c):
    return str(int(c)) if float(c).is_integer() else str(c)


def convolve(deals, max_work=None):
    """deals: list of (amount:int, p:float) -> dict total -> prob (or None if max_work exceeded)."""
    pmf = {0: 1.0}
    n_deals = len(deals)
    for idx, (amt, p) in enumerate(deals):
        if max_work is not None and len(pmf) * (n_deals - idx) > max_work:
            return None
        iamt = int(amt)
        nxt = {}
        one_m_p = 1.0 - p
        for t, pr in pmf.items():
            nxt[t] = nxt.get(t, 0.0) + pr * one_m_p
            nxt[t + iamt] = nxt.get(t + iamt, 0.0) + pr * p
        pmf = nxt
    return pmf


def concentration(deals_ids, deals, pmf_var_total):
    ev = [(i, a * p) for i, (a, p) in zip(deals_ids, deals)]
    tot = sum(v for _, v in ev)
    top = sorted(ev, key=lambda t: -t[1])[:3]
    top3_share = (sum(v for _, v in top) / tot) if tot > 0 else None
    if pmf_var_total > 0:
        var_share = {i: a * a * p * (1 - p) / pmf_var_total for i, (a, p) in zip(deals_ids, deals)}
    else:
        var_share = {i: None for i in deals_ids}
    return {"top3": [i for i, _ in top], "top3_share": top3_share, "variance_share": var_share}


def summarise_exact(deals, closed, target, call_pairs, cost_ratio=None, max_work=None):
    pmf = convolve(deals, max_work=max_work)
    if pmf is None:
        return None
    xs = sorted(pmf)
    ps = [pmf[x] for x in xs]
    ev = sum(a * p for a, p in deals)
    var = sum(a * a * p * (1 - p) for a, p in deals)
    tail_base = 0 if closed is None else closed
    tail = lambda thr: sum(pr for x, pr in pmf.items() if tail_base + x >= thr - 1e-9)
    out = {
        "ev_open": ev,
        "ev_total": None if closed is None else (closed + ev),
        "sd": var ** 0.5,
        "p10": tail_base + quantile_from_pmf(xs, ps, 0.10),
        "p50": tail_base + quantile_from_pmf(xs, ps, 0.50),
        "p90": tail_base + quantile_from_pmf(xs, ps, 0.90),
        "p_ge_target": None if target is None else tail(target),
        "p_ge_calls": {lbl: tail(val) for lbl, val in call_pairs},
        "mass": sum(ps),
    }
    if cost_ratio:  # cost of calling too high / too low; critical fractile cu/(cu+co)
        out["loss_call"] = tail_base + quantile_from_pmf(xs, ps, 1 / (1 + cost_ratio))
        out["loss_fractile"] = 1 / (1 + cost_ratio)
    return out


def _mc_quantile(sorted_totals, closed, f):
    idx = min(len(sorted_totals) - 1, max(0, math.ceil(f * len(sorted_totals)) - 1))
    return closed + sorted_totals[idx]


def _mc_tail(sorted_totals, closed, thr):
    n = len(sorted_totals)
    return sum(1 for x in sorted_totals if closed + x >= thr - 1e-9) / n


def _mc_se(p_hat, draws):
    return (p_hat * (1.0 - p_hat) / draws) ** 0.5


def run_monte_carlo(scored_rows, closed, target, call_pairs, cost_ratio=None, seed=42, draws=20000):
    if draws < 1:
        raise InputValidationError("--draws must be >= 1")
    rng = random.Random(seed)
    rand = rng.random
    deal_tuples = [(r["amount"], r["p_count"], r["p_dollar"]) for r in scored_rows]
    totals_c = [0.0] * draws
    totals_d = [0.0] * draws
    for i in range(draws):
        sc = 0.0
        sd_tot = 0.0
        for amt, pc, pd in deal_tuples:
            u = rand()
            if u < pc:
                sc += amt
            if u < pd:
                sd_tot += amt
        totals_c[i] = sc
        totals_d[i] = sd_tot
    totals_c.sort()
    totals_d.sort()

    out = {}
    tail_base = 0 if closed is None else closed
    for name, key, arr in (
        ("reference_class", "p_count", totals_c),
        ("size_sensitivity", "p_dollar", totals_d),
    ):
        deals = [(r["amount"], r[key]) for r in scored_rows]
        ev = sum(a * p for a, p in deals)
        var = sum(a * a * p * (1 - p) for a, p in deals)
        p_target = None if target is None else _mc_tail(arr, tail_base, target)
        p_calls = {lbl: _mc_tail(arr, tail_base, val) for lbl, val in call_pairs}
        se_calls = {lbl: _mc_se(pv, draws) for lbl, pv in p_calls.items()}
        entry = {
            "ev_open": ev,
            "ev_total": None if closed is None else (closed + ev),
            "sd": var ** 0.5,
            "p10": _mc_quantile(arr, tail_base, 0.10),
            "p50": _mc_quantile(arr, tail_base, 0.50),
            "p90": _mc_quantile(arr, tail_base, 0.90),
            "p_ge_target": p_target,
            "p_ge_calls": p_calls,
            "mc_se_target": None if p_target is None else _mc_se(p_target, draws),
            "mc_se_calls": se_calls,
            "mass": 1.0,
        }
        if cost_ratio:
            entry["loss_call"] = _mc_quantile(arr, tail_base, 1 / (1 + cost_ratio))
            entry["loss_fractile"] = 1 / (1 + cost_ratio)
        out[name] = entry
    return out


def _attach_unscored_and_conc(entry, scored_rows, key, unscored_rows, warnings):
    deals = [(r["amount"], r[key]) for r in scored_rows]
    var = entry["sd"] ** 2
    entry["concentration"] = concentration([r["deal_id"] for r in scored_rows], deals, var)
    if var == 0:
        warnings.append("outcome variance is 0; variance_share values are null")
    if unscored_rows:
        unscored_amt = sum(r["amount"] for r in unscored_rows)
        entry["unscored"] = {
            "n": len(unscored_rows),
            "amount": unscored_amt,
            "deals": [{"deal_id": r["deal_id"], "amount": r["amount"], "class": r["class"]} for r in unscored_rows],
            "p50_bracket": [entry["p50"], entry["p50"] + unscored_amt],
            "p10_p90_bracket": [entry["p10"], entry["p90"] + unscored_amt],
        }


def _compute_pair(scored_rows, unscored_rows, closed, target, call_pairs, cost_ratio, seed, draws, method, max_exact_states, warnings):
    all_ints = all(_is_int_amount(r["amount"]) for r in scored_rows)
    if method == "exact" and not all_ints:
        raise InputValidationError("exact convolution requires integer amounts; use --method auto or --method mc")

    res = None
    method_used = "exact convolution"
    if method in ("auto", "exact") and all_ints:
        max_work = None if method == "exact" else max_exact_states
        rc = summarise_exact([(r["amount"], r["p_count"]) for r in scored_rows], closed, target, call_pairs, cost_ratio, max_work)
        if rc is not None:
            ss = summarise_exact([(r["amount"], r["p_dollar"]) for r in scored_rows], closed, target, call_pairs, cost_ratio, max_work)
            if ss is not None:
                res = {"reference_class": rc, "size_sensitivity": ss}
        if res is None and method == "exact":
            raise InputValidationError("exact convolution exceeded max_exact_states")

    if res is None:
        method_used = "monte_carlo"
        res = run_monte_carlo(scored_rows, closed, target, call_pairs, cost_ratio=cost_ratio, seed=seed, draws=draws)

    for name, key in (("reference_class", "p_count"), ("size_sensitivity", "p_dollar")):
        _attach_unscored_and_conc(res[name], scored_rows, key, unscored_rows, warnings)
    return res, method_used


def run(
    data,
    what_if=None,
    cost_ratio=None,
    target=None,
    calls=None,
    seed=42,
    draws=20000,
    method="auto",
    max_exact_states=2000000,
    meta_out=None,
):
    for req in ("deals", "classes", "target", "closed_to_date"):
        if req not in data or data[req] is None:
            raise InputValidationError("missing required fields", missing=[req])
    target = data["target"] if target is None else target
    closed = data["closed_to_date"]
    raw_calls = list(calls) if calls is not None else list(data.get("submitted_calls", []))
    call_pairs = [(_call_label(c), c) for c in raw_calls]

    warnings = []
    rows = assign(data, what_if, warnings_out=warnings)
    scored_rows = [r for r in rows if r["p_count"] is not None]
    unscored_rows = [r for r in rows if r["p_count"] is None]
    if unscored_rows:
        warnings.append(f"{len(unscored_rows)} deal(s) are unscored and excluded from EV (see unscored bracket)")

    res, method_used = _compute_pair(
        scored_rows, unscored_rows, closed, target, call_pairs, cost_ratio, seed, draws, method, max_exact_states, warnings
    )

    opp_types = sorted({r["opp_type"] for r in rows})
    if len(opp_types) > 1:
        targets_by_ot = data.get("targets_by_opp_type") or {}
        closed_by_ot = data.get("closed_by_opp_type") or {}
        by_ot = {}
        for ot in opp_types:
            ot_scored = [r for r in scored_rows if r["opp_type"] == ot]
            ot_unscored = [r for r in unscored_rows if r["opp_type"] == ot]
            ot_target = targets_by_ot.get(ot)
            ot_closed = closed_by_ot.get(ot) if ot in closed_by_ot else (0 if ot_target is not None else None)
            ot_res, _ = _compute_pair(
                ot_scored, ot_unscored, ot_closed, ot_target, [], cost_ratio, seed, draws, method, max_exact_states, []
            )
            by_ot[ot] = ot_res
        res["by_opp_type"] = by_ot

    if meta_out is not None:
        meta_out["method"] = method_used
        meta_out["warnings"] = list(dict.fromkeys(warnings))
        if method_used == "monte_carlo":
            meta_out["seed"] = seed
            meta_out["draws"] = draws
    return res


def main():
    ap = argparse.ArgumentParser(description="Compute open-pipeline outcome distribution.")
    ap.add_argument("--input", required=True, help="JSON input file")
    ap.add_argument("--what-if", action="append", default=[], help="DEAL=STAGE")
    ap.add_argument("--cost-ratio", type=float, help="Over-call to under-call cost ratio")
    ap.add_argument("--target", type=float, help="Override target from input JSON")
    ap.add_argument("--call", type=float, action="append", default=None, help="Submitted call threshold (repeatable)")
    ap.add_argument("--seed", type=int, default=42, help="Random seed for Monte Carlo fallback")
    ap.add_argument("--draws", type=int, default=20000, help="Monte Carlo simulation draws")
    ap.add_argument("--method", choices=["auto", "exact", "mc"], default="auto", help="Distribution engine")
    ap.add_argument("--max-exact-states", type=int, default=2000000, help="Exact convolution state-work cap")
    a = ap.parse_args()

    data = load_json_input(a.input, required=["deals", "classes", "target", "closed_to_date"])
    ov = _parse_what_if(a.what_if)
    meta = {}
    res = run(
        data,
        what_if=ov,
        cost_ratio=a.cost_ratio,
        target=a.target,
        calls=a.call,
        seed=a.seed,
        draws=a.draws,
        method=a.method,
        max_exact_states=a.max_exact_states,
        meta_out=meta,
    )
    assumptions = {"independence": True, "method": meta["method"]}
    if meta["method"] == "monte_carlo":
        assumptions["seed"] = meta["seed"]
        assumptions["draws"] = meta["draws"]
    warnings = ["deal outcomes assumed independent"] + meta.get("warnings", [])
    print(json.dumps({
        "inputs": {"mode": "summary"},
        "results": res,
        "assumptions": assumptions,
        "warnings": warnings,
        "version": VERSION,
    }, indent=2))


if __name__ == "__main__":
    run_cli(main)
