#!/usr/bin/env python3
"""Map Salesforce, HubSpot, or generic CRM CSV exports onto the canonical schema.

Converts CSV opportunity exports into canonical JSON accepted by forecast_range.py,
reference_class.py, coverage.py, and commit_check.py. Validates required fields,
currency amounts, dates, and survivorship in win-loss mode (exit code 2 on errors).

Usage: python validate_schema.py --csv opps.csv [--map mapping.json] [--meta meta.json]
                                 [--mode forecast|win-loss|readiness] [--unit 1000]
"""
import argparse
import csv
from datetime import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(HERE, "..", "..", "shared"))

from sicore.io import InputValidationError, load_json_input, run_cli  # noqa: E402

BUILTIN_ALIASES = {
    "id": {"id", "opportunity id", "opportunityid", "record id", "recordid", "deal id", "dealid", "opp id"},
    "stage": {"stage", "stagename", "stage name", "deal stage", "dealstage"},
    "amount": {"amount", "deal amount", "arr", "acv", "value", "total amount"},
    "close_date": {"close date", "closedate", "expected close date"},
    "category": {"category", "forecast category", "forecastcategory", "forecastcategoryname", "forecast category name"},
    "opp_type": {"opp type", "type", "deal type", "dealtype", "opportunity type"},
    "pushes": {"pushes", "push count", "close date pushes"},
    "status": {"status", "deal status", "outcome", "iswon", "is won"},
    "segment": {"segment", "market segment", "region"},
    "owner_id": {"owner id", "ownerid", "deal owner", "opportunity owner", "owner"},
    "account_id": {"account id", "accountid", "company id"},
    "source": {"source", "lead source", "leadsource"},
    "competitor": {"competitor", "primary competitor"},
    "loss_reason": {"loss reason", "closed lost reason", "close lost reason"},
    "closed_date": {"closed date", "actual close date"},
}

PII_PATTERNS = re.compile(r"\b(?:e?mail|phone|mobile|cell|first name|last name|contact name|ssn)\b", re.I)

CATEGORY_MAP = {
    "commit": "commit",
    "best case": "best_case",
    "best_case": "best_case",
    "bestcase": "best_case",
    "upside": "best_case",
    "pipeline": "pipeline",
    "open": "pipeline",
    "omitted": "omitted",
    "closed": "closed",
}

OPP_TYPE_MAP = {
    "new business": "new_business",
    "new_business": "new_business",
    "newbusiness": "new_business",
    "new": "new_business",
    "new logo": "new_business",
    "expansion": "expansion",
    "existing business": "expansion",
    "existing_business": "expansion",
    "upsell": "expansion",
    "cross sell": "expansion",
    "renewal": "renewal",
    "renew": "renewal",
}

STATUS_MAP = {
    "won": "won",
    "closed won": "won",
    "closedwon": "won",
    "true": "won",
    "1": "won",
    "lost": "lost",
    "closed lost": "lost",
    "closedlost": "lost",
    "false": "lost",
    "0": "lost",
    "no decision": "no_decision",
    "no_decision": "no_decision",
    "stalled": "no_decision",
    "disqualified": "disqualified",
    "open": "open",
}

REQUIRED_BY_MODE = {
    "forecast": ("id", "stage", "amount"),
    "win-loss": ("id", "status", "amount"),
    "readiness": ("id", "stage", "amount"),
}


def _norm_header(h):
    return re.sub(r"[^a-z0-9]+", " ", h.strip().lower()).strip()


def _resolve_mapping(headers, user_map=None):
    user_map = user_map or {}
    norm_to_raw = {_norm_header(h): h for h in headers}
    mapping = {}
    used_raw = set()

    # Apply explicit user mapping first (supports raw header -> canonical or canonical -> raw header)
    for k, v in user_map.items():
        if k in headers and isinstance(v, str):
            mapping[v] = k
            used_raw.add(k)
        elif v in headers and isinstance(k, str):
            mapping[k] = v
            used_raw.add(v)

    for canonical, aliases in BUILTIN_ALIASES.items():
        if canonical in mapping:
            continue
        for nh, raw in norm_to_raw.items():
            if raw not in used_raw and (nh == canonical.replace("_", " ") or nh in aliases):
                mapping[canonical] = raw
                used_raw.add(raw)
                break
    return mapping


def _parse_amount(raw, unit, row_idx):
    s = re.sub(r"[\s$,]", "", str(raw or ""))
    if not s:
        raise InputValidationError(f"row {row_idx}: missing amount", missing=[f"rows[{row_idx}].amount"])
    try:
        val = float(s) / unit
    except ValueError as exc:
        raise InputValidationError(f"row {row_idx}: invalid amount '{raw}'") from exc
    if val < 0:
        raise InputValidationError(f"row {row_idx}: negative amount '{raw}'")
    return int(round(val)) if abs(val - round(val)) < 1e-9 else round(val, 4)


def _parse_date(raw, row_idx, field):
    s = str(raw or "").strip()
    if not s:
        return None
    for fmt in ("%Y-%m-%d", "%m/%d/%Y", "%Y/%m/%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(s[:10], fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    try:
        datetime.fromisoformat(s.replace("Z", "+00:00"))
        return s[:10]
    except ValueError as exc:
        raise InputValidationError(f"row {row_idx}: unparseable date '{raw}' for {field}") from exc


def convert_csv(csv_path, mapping_override=None, meta=None, mode="forecast", unit=1.0):
    try:
        with open(csv_path, encoding="utf-8-sig", newline="") as fh:
            reader = csv.DictReader(fh)
            headers = reader.fieldnames or []
            rows = list(reader)
    except FileNotFoundError as exc:
        raise InputValidationError(f"CSV file not found: {csv_path}", missing=[csv_path]) from exc
    except OSError as exc:
        raise InputValidationError(f"cannot read CSV file: {csv_path} ({exc})") from exc

    if not headers:
        raise InputValidationError("CSV file has no header row", missing=["headers"])
    if not rows:
        raise InputValidationError("CSV file contains zero data rows", missing=["rows"])
    if unit <= 0:
        raise InputValidationError("--unit must be > 0")

    mapping = _resolve_mapping(headers, mapping_override)
    req = REQUIRED_BY_MODE[mode]
    missing_cols = [c for c in req if c not in mapping]
    if missing_cols:
        raise InputValidationError("missing required canonical columns in CSV", missing=missing_cols)

    warnings = []
    pii_cols = [h for h in headers if PII_PATTERNS.search(_norm_header(h))]
    if pii_cols:
        warnings.append(f"contact PII column(s) detected: {', '.join(pii_cols)}; drop before sharing")

    deals = []
    for idx, r in enumerate(rows, 1):
        did = str(r.get(mapping["id"], "") or "").strip()
        if not did:
            raise InputValidationError(f"row {idx}: missing id", missing=[f"rows[{idx}].id"])
        amt = _parse_amount(r.get(mapping["amount"]), unit, idx)
        deal = {"id": did, "amount": amt}

        if "stage" in mapping:
            stg = str(r.get(mapping["stage"], "") or "").strip()
            if not stg and mode == "forecast":
                raise InputValidationError(f"row {idx}: missing stage", missing=[f"rows[{idx}].stage"])
            if stg:
                deal["stage"] = stg

        if "category" in mapping:
            raw_cat = str(r.get(mapping["category"], "") or "").strip().lower()
            if raw_cat:
                deal["category"] = CATEGORY_MAP.get(raw_cat, raw_cat.replace(" ", "_"))

        if "opp_type" in mapping:
            raw_ot = str(r.get(mapping["opp_type"], "") or "").strip().lower()
            if raw_ot:
                deal["opp_type"] = OPP_TYPE_MAP.get(raw_ot, raw_ot.replace(" ", "_"))

        if "pushes" in mapping:
            raw_p = str(r.get(mapping["pushes"], "") or "").strip()
            if raw_p:
                try:
                    deal["pushes"] = int(float(raw_p))
                except ValueError as exc:
                    raise InputValidationError(f"row {idx}: invalid pushes '{raw_p}'") from exc

        if "status" in mapping:
            raw_st = str(r.get(mapping["status"], "") or "").strip().lower()
            if raw_st:
                deal["status"] = STATUS_MAP.get(raw_st, raw_st.replace(" ", "_"))

        for df in ("close_date", "closed_date"):
            if df in mapping:
                parsed = _parse_date(r.get(mapping[df]), idx, df)
                if parsed:
                    deal[df] = parsed

        for opt in ("segment", "owner_id", "account_id", "source", "competitor", "loss_reason"):
            if opt in mapping:
                val = str(r.get(mapping[opt], "") or "").strip()
                if val:
                    deal[opt] = val

        deals.append(deal)

    if mode == "win-loss":
        closed = [d.get("status") for d in deals if d.get("status") in ("won", "lost", "no_decision", "disqualified")]
        if closed and all(s == "won" for s in closed):
            raise InputValidationError("won-only data rejected for win-loss rate calculations (survivorship bias)")

    out = {
        "inputs": {"mode": mode, "csv_rows": len(deals), "unit": unit},
        "mapping": {k: v for k, v in mapping.items()},
        "deals": deals,
        "warnings": warnings,
        "version": "0.1.0",
    }
    if meta:
        for k, v in meta.items():
            if k not in ("deals", "mapping"):
                out[k] = v
    return out


def main():
    ap = argparse.ArgumentParser(description="Validate and map CRM CSV export to canonical JSON.")
    ap.add_argument("--input", "--csv", dest="csv_path", required=True, help="Path to CRM opportunities CSV")
    ap.add_argument("--map", dest="map_path", help="Optional JSON column mapping override")
    ap.add_argument("--meta", dest="meta_path", help="Optional JSON metadata (target, closed_to_date, classes, ...)")
    ap.add_argument("--mode", choices=["forecast", "win-loss", "readiness"], default="forecast")
    ap.add_argument("--unit", type=float, default=1.0, help="Divide currency amounts by unit (e.g. 1000 for $k)")
    ap.add_argument("--seed", type=int, default=42, help="Reserved deterministic seed")
    a = ap.parse_args()

    user_map = load_json_input(a.map_path) if a.map_path else None
    meta = load_json_input(a.meta_path) if a.meta_path else None
    unit = meta.get("unit_scale", a.unit) if (meta and a.unit == 1.0) else a.unit
    res = convert_csv(a.csv_path, mapping_override=user_map, meta=meta, mode=a.mode, unit=unit)
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    run_cli(main)
