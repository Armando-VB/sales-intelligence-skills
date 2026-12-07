#!/usr/bin/env python3
"""Validate the Actions table of an output against the action contract.

Rules (see references/shared/action-contract.md): the If cell holds an observable token
and a threshold/state; Owner is exactly one role; By is a date or cadence; Then is
not a vague verb alone; at most 7 actions (X).

Usage: python action_contract_check.py output.md   (exit 0 pass, 1 fail)
"""
import re, sys, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
FIELDS = ["opportunity_id","account_id","owner_id","opp_type","created_date","stage","stage_entered_date",
          "amount","close_date","forecast_category","status","closed_date","loss_reason","competitor","segment",
          "source","product","next_step_date","last_activity_date","push_count","snapshot_date","period","target",
          "actuals","forecast_submissions","activity_log","usage_log","interventions","price_lines",
          "days_in_stage","period_week"]
EVENTS = ["snapshot", "quarter close", "actuals posted", "deal created", "stage change"]
ALIASES = ["pushed twice", "reference-class p50"]
COMPARATORS = re.compile(r"[=<>≥≤]|\bis still\b|\bmoves?\b|\brises?\b|\bis posted\b|\bposted\b|\bdiffers\b|\d")
CADENCES = ["daily", "weekly at each snapshot", "weekly", "monthly", "quarterly", "per occurrence"]
VAGUE = {"improve", "focus on", "optimise", "optimize", "review"}
MAX_ACTIONS = 7


def parse_table(md):
    rows, header = [], None
    for line in md.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
            continue
        if header is None and "owner" in " ".join(cells).lower() and "then" in " ".join(cells).lower():
            header = [c.lower() for c in cells]
            continue
        if header and len(cells) == len(header):
            rows.append(dict(zip(header, cells)))
    return rows


def col(row, name):
    for k, v in row.items():
        if k.startswith(name):
            return v
    return ""


def check_row(r):
    errs = []
    cue = col(r, "if")
    low = cue.lower()
    has_token = (any(re.search(rf"`?\b{f}\b`?", cue) for f in FIELDS)
                 or any(e in low for e in EVENTS) or any(a in low for a in ALIASES)
                 or re.search(r"`(inputs|results)\.[\w.]+`", cue))
    if not has_token:
        errs.append("If: no observable token (canonical field, declared event or script output path)")
    if not COMPARATORS.search(cue):
        errs.append("If: no threshold, comparator or state")
    owner = col(r, "owner")
    if not owner or re.search(r"\band\b|/|,|\(", owner):
        errs.append("Owner: must be exactly one role or name")
    by = col(r, "by")
    ok = (re.fullmatch(r"(Mon|Tue|Wed|Thu|Fri|Sat|Sun)?\s*wk\s*\d+", by.split("(")[0].strip())
          or re.fullmatch(r"\d{4}-\d{2}-\d{2}", by.strip())
          or any(by.lower().startswith(c) for c in CADENCES))
    if not ok:
        errs.append("By: must be a date or a cadence")
    then = col(r, "then").strip().rstrip(".").lower()
    if not then or then in VAGUE:
        errs.append("Then: vague or empty")
    return errs


def check(md):
    rows = parse_table(md)
    problems = []
    if not rows:
        problems.append((0, "no Actions table found"))
    if len(rows) > MAX_ACTIONS:
        problems.append((0, f"more than {MAX_ACTIONS} actions"))
    for i, r in enumerate(rows, 1):
        for e in check_row(r):
            problems.append((i, e))
    return rows, problems


if __name__ == "__main__":
    text = open(sys.argv[1], encoding="utf-8").read()
    rows, problems = check(text)
    print(json.dumps({"actions": len(rows), "problems": [{"row": i, "problem": e} for i, e in problems]}, indent=2))
    sys.exit(1 if problems else 0)
