#!/usr/bin/env python3
"""Validate the Actions table of an output against the action contract.

Rules (see references/shared/action-contract.md): the If cell holds an observable token
and a threshold/state; Owner is exactly one role; By is a date or cadence; Then is
not a vague verb alone; at most 7 actions (X).

Usage: python action_contract_check.py [--input] output.md [--extra-fields fields.json]
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "shared"))

from sicore.io import InputValidationError, run_cli  # noqa: E402

AMBIGUOUS_FIELDS = {"stage", "amount", "status", "source", "product", "period", "target"}
COMPARATORS = re.compile(
    r"[=<>≥≤]"
    r"|\bis still\b|\bmoves?\b|\bmoved\b|\brises?\b|\bfalls?\b|\bdrops?\b|\bexceeds?\b|\breaches?\b"
    r"|\bis posted\b|\bposted\b|\bdiffers\b"
    r"|\bpushed\s+(?:once|twice|\d+\s+times)\b"
    r"|\b\d+(?:\.\d+)?\s*(?:%|days?|wks?|weeks?|months?|quarters?|hrs?|hours?|pts?|bps|x|×)\b"
    r"|\$\s*\d"
)
CADENCES = ["daily", "weekly at each snapshot", "weekly", "monthly", "quarterly", "per occurrence"]
VAGUE_PREFIX = re.compile(r"^(?:review|improve|focus on|optimise|optimize|monitor|look into)\b", re.I)
SNAPSHOT_PHRASE = re.compile(
    r"\b(?:at|in|after|each|weekly|friday|monday)\b[^|]*\bsnapshot\b|\bsnapshot\s+(?:diff|posted|taken|run)\b",
    re.I,
)
CONCRETE_DELIVERABLE = re.compile(
    r"(?:sales-intelligence-[a-z0-9-]+|=|checklist|criteria|snapshot|table|envelope)",
    re.I,
)
MAX_ACTIONS = 7


def _load_cue_vocab(extra_fields=None):
    cue_path = os.path.join(HERE, "cue_aliases.json")
    if not os.path.exists(cue_path):
        raise InputValidationError(f"cue vocabulary missing: {cue_path}", missing=[cue_path])
    data = json.load(open(cue_path, encoding="utf-8"))
    fields = list(data.get("fields", []))
    events = list(data.get("events", []))
    aliases = list(data.get("aliases", {}).keys())
    if extra_fields:
        for item in extra_fields:
            if not isinstance(item, dict) or not item.get("field") or not item.get("source"):
                raise InputValidationError("each extra field must include non-empty 'field' and 'source'")
            fields.append(item["field"])
    return fields, events, aliases


def _load_extra_fields(path):
    try:
        items = json.load(open(path, encoding="utf-8"))
    except FileNotFoundError as exc:
        raise InputValidationError(f"extra-fields file not found: {path}", missing=[path]) from exc
    except (OSError, json.JSONDecodeError) as exc:
        raise InputValidationError(f"invalid extra-fields JSON in {path}: {exc}") from exc
    if not isinstance(items, list):
        raise InputValidationError("extra-fields JSON must be a list of {'field', 'source'} objects")
    return items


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


def _has_field_token(cue, fields):
    for f in fields:
        esc = re.escape(f)
        if f in AMBIGUOUS_FIELDS:
            if re.search(rf"`{esc}`", cue) or re.search(rf"\b{esc}\b\s*(?:[=<>≥≤:])", cue):
                return True
        else:
            if re.search(rf"`?\b{esc}\b`?", cue):
                return True
    return False


def check_row(r, vocab=None):
    fields, events, aliases = vocab if vocab is not None else _load_cue_vocab()
    errs = []
    cue = col(r, "if")
    low = cue.lower()
    standalone_events = [e for e in events if e.lower() != "snapshot"]
    has_standalone_event = any(e.lower() in low for e in standalone_events)
    has_snapshot_event = "snapshot" in [e.lower() for e in events] and bool(SNAPSHOT_PHRASE.search(cue))
    has_token = (
        _has_field_token(cue, fields)
        or has_standalone_event
        or has_snapshot_event
        or any(a.lower() in low for a in aliases)
        or bool(re.search(r"`(inputs|results)\.[\w.]+`", cue))
    )
    if not has_token:
        errs.append("If: no observable token (canonical field, declared event or script output path)")
    if not (COMPARATORS.search(cue) or has_standalone_event):
        errs.append("If: no threshold, comparator or state")
    owner = col(r, "owner")
    if not owner or re.search(r"\band\b|/|,|\(", owner):
        errs.append("Owner: must be exactly one role or name")
    by = col(r, "by")
    ok = (
        re.fullmatch(r"(Mon|Tue|Wed|Thu|Fri|Sat|Sun)?\s*wk\s*\d+", by.split("(")[0].strip())
        or re.fullmatch(r"\d{4}-\d{2}-\d{2}", by.strip())
        or any(by.lower().startswith(c) for c in CADENCES)
    )
    if not ok:
        errs.append("By: must be a date or a cadence")
    then_raw = col(r, "then").strip()
    then = then_raw.rstrip(".").lower()
    if not then:
        errs.append("Then: vague or empty")
    elif VAGUE_PREFIX.search(then_raw):
        has_concrete = (
            _has_field_token(then_raw, fields)
            or bool(CONCRETE_DELIVERABLE.search(then_raw))
        )
        if not has_concrete:
            errs.append("Then: starts with a vague verb without a concrete field, skill, or deliverable")
    return errs


def check(md, extra_fields=None):
    vocab = _load_cue_vocab(extra_fields=extra_fields)
    rows = parse_table(md)
    problems = []
    if not rows:
        problems.append((0, "no Actions table found"))
    if len(rows) > MAX_ACTIONS:
        problems.append((0, f"more than {MAX_ACTIONS} actions"))
    for i, r in enumerate(rows, 1):
        for e in check_row(r, vocab=vocab):
            problems.append((i, e))
    return rows, problems


def main():
    ap = argparse.ArgumentParser(description="Validate an Actions markdown table against the action contract.")
    ap.add_argument("path", nargs="?", help="Markdown file containing the Actions table")
    ap.add_argument("--input", dest="input_flag", help="Markdown file path (alternative to positional path)")
    ap.add_argument("--extra-fields", help="JSON list of custom CRM fields: [{\"field\": ..., \"source\": ...}]")
    args = ap.parse_args()
    target = args.input_flag or args.path
    if not target:
        raise InputValidationError("missing required markdown input path", missing=["input"])
    try:
        text = open(target, encoding="utf-8").read()
    except FileNotFoundError as exc:
        raise InputValidationError(f"input file not found: {target}", missing=[target]) from exc
    except OSError as exc:
        raise InputValidationError(f"cannot read input file: {target} ({exc})") from exc

    extra = _load_extra_fields(args.extra_fields) if args.extra_fields else None
    rows, problems = check(text, extra_fields=extra)
    print(json.dumps({"actions": len(rows), "problems": [{"row": i, "problem": e} for i, e in problems]}, indent=2))
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    run_cli(main)
