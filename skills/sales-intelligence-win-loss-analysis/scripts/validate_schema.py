#!/usr/bin/env python3
"""Map Salesforce, HubSpot, or generic CRM CSV exports onto the canonical schema.

Converts CSV opportunity exports into canonical JSON accepted by forecast_range.py,
reference_class.py, coverage.py, and commit_check.py. Enforces required columns,
closed-row exclusion in forecast mode, full opp_type normalization, single-currency
validation, duplicate-ID checks, unambiguous date parsing, and survivorship in
win-loss mode (exit code 2 on validation errors).

Usage: python validate_schema.py --csv opps.csv [--map mapping.json] [--meta meta.json]
                                 [--mode forecast|win-loss|readiness] [--unit 1000]
                                 [--date-format auto|iso|mdy|dmy]
                                 [--opp-type-map types.json] [--closed-stages "Closed Won,Lost"]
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

from sicore import VERSION  # noqa: E402
from sicore.io import InputValidationError, load_json_input, run_cli  # noqa: E402

BUILTIN_ALIASES = {
    "id": {"id", "opportunity id", "opportunityid", "record id", "recordid", "deal id", "dealid", "opp id"},
    "stage": {"stage", "stagename", "stage name", "deal stage", "dealstage"},
    "amount": {"amount", "deal amount", "arr", "acv", "value", "total amount", "amount converted"},
    "close_date": {"close date", "closedate", "expected close date"},
    "category": {"category", "forecast category", "forecastcategory", "forecastcategoryname", "forecast category name"},
    "opp_type": {"opp type", "type", "deal type", "dealtype", "opportunity type"},
    "pushes": {"pushes", "push count", "close date pushes"},
    "status": {"status", "deal status", "outcome", "iswon", "is won"},
    "is_closed": {"isclosed", "is closed"},
    "currency": {"currency", "currencyisocode", "currency iso code", "amount currency", "deal currency", "deal currency code"},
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
    "newbusiness": "new_business",
    "new": "new_business",
    "new customer": "new_business",
    "newcustomer": "new_business",
    "new logo": "new_business",
    "initial sale": "new_business",
    "expansion": "expansion",
    "existing business": "expansion",
    "existingbusiness": "expansion",
    "existing customer": "expansion",
    "existing customer upgrade": "expansion",
    "existing customer replacement": "expansion",
    "existing customer downgrade": "expansion",
    "existing customer expansion": "expansion",
    "existing customer add on": "expansion",
    "upsell": "expansion",
    "up sell": "expansion",
    "cross sell": "expansion",
    "add on": "expansion",
    "addon": "expansion",
    "upgrade": "expansion",
    "renewal": "renewal",
    "renew": "renewal",
    "existing customer renewal": "renewal",
    "contract renewal": "renewal",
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
    "closed no decision": "no_decision",
    "stalled": "no_decision",
    "disqualified": "disqualified",
    "open": "open",
}

DEFAULT_CLOSED_STAGES = {
    "closed won",
    "closedwon",
    "closed lost",
    "closedlost",
    "closed no decision",
    "disqualified",
    "cancelled",
    "canceled",
}

REQUIRED_BY_MODE = {
    "forecast": ("id", "stage", "amount"),
    "win-loss": ("id", "status", "amount"),
    "readiness": ("id", "stage", "amount"),
}

SYMBOL_CURRENCY = {"$": "$", "€": "EUR", "£": "GBP", "¥": "JPY"}
ISO_PREFIX_RE = re.compile(r"^([A-Z]{3})\s+(.+)$")
ISO_SUFFIX_RE = re.compile(r"^(.+?)\s+([A-Z]{3})$")
SLASH_DATE_RE = re.compile(r"^(\d{1,2})[/-](\d{1,2})[/-](\d{4})$")


def _norm_header(h):
    return re.sub(r"[^a-z0-9]+", " ", str(h).strip().lower()).strip()


def _resolve_mapping(headers, user_map=None):
    user_map = user_map or {}
    norm_to_raw = {_norm_header(h): h for h in headers}
    mapping = {}
    used_raw = set()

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
    s = str(raw or "").strip()
    if not s:
        raise InputValidationError(f"row {row_idx}: missing amount", missing=[f"rows[{row_idx}].amount"])

    cell_currency = None
    m_pre = ISO_PREFIX_RE.match(s)
    m_suf = ISO_SUFFIX_RE.match(s)
    if m_pre:
        cell_currency, s = m_pre.group(1), m_pre.group(2).strip()
    elif m_suf:
        s, cell_currency = m_suf.group(1).strip(), m_suf.group(2)

    for sym, code in SYMBOL_CURRENCY.items():
        if sym in s:
            if cell_currency is None:
                cell_currency = code
            s = s.replace(sym, "")

    cleaned = re.sub(r"[\s,]", "", s)
    if not cleaned:
        raise InputValidationError(f"row {row_idx}: missing amount", missing=[f"rows[{row_idx}].amount"])
    try:
        val = float(cleaned) / unit
    except ValueError as exc:
        raise InputValidationError(f"row {row_idx}: invalid amount '{raw}'") from exc
    if val < 0:
        raise InputValidationError(f"row {row_idx}: negative amount '{raw}'")
    parsed = int(round(val)) if abs(val - round(val)) < 1e-9 else round(val, 4)
    return parsed, cell_currency


def _is_iso_date(s):
    if re.match(r"^\d{4}[-/]\d{1,2}[-/]\d{1,2}(?:[T\s].*)?$", s):
        return True
    return False


def _infer_date_format(rows, mapping, date_format):
    if date_format != "auto":
        return date_format
    saw_a_gt_12 = False
    saw_b_gt_12 = False
    sample_ambig = None
    for r in rows:
        for df in ("close_date", "closed_date"):
            if df not in mapping:
                continue
            s = str(r.get(mapping[df], "") or "").strip()
            if not s or _is_iso_date(s):
                continue
            m = SLASH_DATE_RE.match(s)
            if m:
                a, b = int(m.group(1)), int(m.group(2))
                if a > 12:
                    saw_a_gt_12 = True
                if b > 12:
                    saw_b_gt_12 = True
                if 1 <= a <= 12 and 1 <= b <= 12 and a != b and sample_ambig is None:
                    sample_ambig = s

    if saw_a_gt_12 and saw_b_gt_12:
        raise InputValidationError("inconsistent date formats in CSV (values > 12 in both month and day positions)")
    if saw_a_gt_12:
        return "dmy"
    if saw_b_gt_12:
        return "mdy"
    if sample_ambig is not None:
        raise InputValidationError(
            f"ambiguous date '{sample_ambig}'; specify --date-format mdy or --date-format dmy"
        )
    return "iso"


def _parse_date(raw, row_idx, field, resolved_fmt):
    s = str(raw or "").strip()
    if not s:
        return None
    if re.match(r"^\d{4}-\d{1,2}-\d{1,2}$", s):
        try:
            return datetime.strptime(s, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError as exc:
            raise InputValidationError(f"row {row_idx}: invalid date '{raw}' for {field}") from exc
    if re.match(r"^\d{4}/\d{1,2}/\d{1,2}$", s):
        try:
            return datetime.strptime(s, "%Y/%m/%d").strftime("%Y-%m-%d")
        except ValueError as exc:
            raise InputValidationError(f"row {row_idx}: invalid date '{raw}' for {field}") from exc
    if "T" in s and re.match(r"^\d{4}-\d{2}-\d{2}T", s):
        try:
            datetime.fromisoformat(s.replace("Z", "+00:00"))
            return s[:10]
        except ValueError as exc:
            raise InputValidationError(f"row {row_idx}: invalid ISO timestamp '{raw}' for {field}") from exc

    m = SLASH_DATE_RE.match(s)
    if m and resolved_fmt in ("mdy", "dmy", "iso"):
        a, b, y = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if resolved_fmt == "iso":
            if a == b and 1 <= a <= 12:
                month, day = a, b
            else:
                raise InputValidationError(f"row {row_idx}: date '{raw}' is not ISO format; pass --date-format mdy|dmy")
        elif resolved_fmt == "mdy":
            month, day = a, b
        else:
            day, month = a, b
        try:
            return datetime(y, month, day).strftime("%Y-%m-%d")
        except ValueError as exc:
            raise InputValidationError(f"row {row_idx}: invalid {resolved_fmt} date '{raw}' for {field}") from exc

    raise InputValidationError(f"row {row_idx}: unparseable date '{raw}' for {field}")


def _build_opp_type_map(extra_map=None):
    merged = dict(OPP_TYPE_MAP)
    if extra_map:
        for k, v in extra_map.items():
            nv = _norm_header(v).replace(" ", "_")
            if nv not in ("new_business", "expansion", "renewal"):
                raise InputValidationError(
                    f"opp-type-map target '{v}' for '{k}' must be new_business, expansion, or renewal"
                )
            merged[_norm_header(k)] = nv
    return merged


def convert_csv(
    csv_path,
    mapping_override=None,
    meta=None,
    mode="forecast",
    unit=1.0,
    date_format="auto",
    opp_type_map=None,
    closed_stages=None,
):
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

    resolved_date_fmt = _infer_date_format(rows, mapping, date_format)
    ot_map = _build_opp_type_map(opp_type_map or (meta.get("opp_type_map") if meta else None))
    closed_set = set(DEFAULT_CLOSED_STAGES)
    if closed_stages:
        closed_set.update(_norm_header(s) for s in closed_stages if str(s).strip())

    amount_hdr_norm = _norm_header(mapping["amount"])
    amount_is_converted = any(tok in amount_hdr_norm for tok in ("converted", "company currency", "home currency"))

    warnings = []
    pii_cols = [h for h in headers if PII_PATTERNS.search(_norm_header(h))]
    if pii_cols:
        warnings.append(f"contact PII column(s) detected: {', '.join(pii_cols)}; drop before sharing")

    seen_ids = set()
    observed_currencies = set()
    deals = []
    excluded_closed = 0

    for idx, r in enumerate(rows, 1):
        did = str(r.get(mapping["id"], "") or "").strip()
        if not did:
            raise InputValidationError(f"row {idx}: missing id", missing=[f"rows[{idx}].id"])
        if did in seen_ids:
            raise InputValidationError(f"row {idx}: duplicate opportunity id '{did}'")
        seen_ids.add(did)

        amt, cell_curr = _parse_amount(r.get(mapping["amount"]), unit, idx)
        row_curr = None
        if "currency" in mapping:
            raw_curr = str(r.get(mapping["currency"], "") or "").strip().upper()
            if raw_curr:
                row_curr = raw_curr
        if not amount_is_converted:
            curr_tok = row_curr or cell_curr
            if curr_tok:
                observed_currencies.add(curr_tok)

        deal = {"id": did, "amount": amt}

        raw_stage = ""
        if "stage" in mapping:
            raw_stage = str(r.get(mapping["stage"], "") or "").strip()
            if not raw_stage and mode == "forecast":
                raise InputValidationError(f"row {idx}: missing stage", missing=[f"rows[{idx}].stage"])
            if raw_stage:
                deal["stage"] = raw_stage

        if "category" in mapping:
            raw_cat = _norm_header(r.get(mapping["category"], "") or "")
            if raw_cat:
                deal["category"] = CATEGORY_MAP.get(raw_cat, raw_cat.replace(" ", "_"))

        if "opp_type" in mapping:
            raw_ot = str(r.get(mapping["opp_type"], "") or "").strip()
            if raw_ot:
                norm_ot = _norm_header(raw_ot)
                if norm_ot not in ot_map:
                    raise InputValidationError(
                        f"row {idx}: unrecognized opp_type '{raw_ot}'; map via --opp-type-map"
                    )
                deal["opp_type"] = ot_map[norm_ot]

        if "pushes" in mapping:
            raw_p = str(r.get(mapping["pushes"], "") or "").strip()
            if raw_p:
                try:
                    deal["pushes"] = int(float(raw_p))
                except ValueError as exc:
                    raise InputValidationError(f"row {idx}: invalid pushes '{raw_p}'") from exc

        if "status" in mapping:
            raw_st = _norm_header(r.get(mapping["status"], "") or "")
            if raw_st:
                deal["status"] = STATUS_MAP.get(raw_st, raw_st.replace(" ", "_"))
        elif raw_stage:
            inferred = STATUS_MAP.get(_norm_header(raw_stage))
            if inferred in ("won", "lost", "no_decision", "disqualified"):
                deal["status"] = inferred

        is_closed_flag = False
        if "is_closed" in mapping:
            raw_ic = _norm_header(r.get(mapping["is_closed"], "") or "")
            is_closed_flag = raw_ic in ("true", "1", "yes")

        for df in ("close_date", "closed_date"):
            if df in mapping:
                parsed = _parse_date(r.get(mapping[df]), idx, df, resolved_date_fmt)
                if parsed:
                    deal[df] = parsed

        for opt in ("segment", "owner_id", "account_id", "source", "competitor", "loss_reason"):
            if opt in mapping:
                val = str(r.get(mapping[opt], "") or "").strip()
                if val:
                    deal[opt] = val

        if mode == "forecast":
            norm_stage = _norm_header(raw_stage)
            if (
                norm_stage in closed_set
                or deal.get("status") in ("won", "lost", "no_decision", "disqualified")
                or deal.get("category") == "closed"
                or is_closed_flag
            ):
                excluded_closed += 1
                continue

        deals.append(deal)

    if not amount_is_converted and len(observed_currencies) > 1:
        raise InputValidationError(
            f"multiple currencies detected ({', '.join(sorted(observed_currencies))}); "
            "export or map a single converted-currency amount column"
        )

    if excluded_closed > 0:
        warnings.append(f"excluded {excluded_closed} closed row(s) from forecast open pipeline")

    if mode == "forecast" and not deals:
        raise InputValidationError("no open deals remain after excluding closed rows")

    if mode == "win-loss":
        closed = [d.get("status") for d in deals if d.get("status") in ("won", "lost", "no_decision", "disqualified")]
        if closed and all(s == "won" for s in closed):
            raise InputValidationError("won-only data rejected for win-loss rate calculations (survivorship bias)")

    out = {
        "inputs": {
            "mode": mode,
            "csv_rows": len(rows),
            "open_deals": len(deals),
            "excluded_closed_rows": excluded_closed,
            "unit": unit,
            "date_format": resolved_date_fmt,
        },
        "mapping": {k: v for k, v in mapping.items()},
        "deals": deals,
        "warnings": warnings,
        "version": VERSION,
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
    ap.add_argument("--date-format", choices=["auto", "iso", "mdy", "dmy"], default="auto", help="Date parsing format")
    ap.add_argument("--opp-type-map", dest="opp_type_map_path", help="Optional JSON map of custom Type values")
    ap.add_argument("--closed-stages", help="Comma-separated additional closed stage names to exclude in forecast mode")
    ap.add_argument("--seed", type=int, default=42, help="Reserved deterministic seed")
    a = ap.parse_args()

    user_map = load_json_input(a.map_path) if a.map_path else None
    meta = load_json_input(a.meta_path) if a.meta_path else None
    ot_map = load_json_input(a.opp_type_map_path) if a.opp_type_map_path else None
    closed_stages = [s.strip() for s in a.closed_stages.split(",")] if a.closed_stages else None
    unit = meta.get("unit_scale", a.unit) if (meta and a.unit == 1.0) else a.unit

    res = convert_csv(
        a.csv_path,
        mapping_override=user_map,
        meta=meta,
        mode=a.mode,
        unit=unit,
        date_format=a.date_format,
        opp_type_map=ot_map,
        closed_stages=closed_stages,
    )
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    run_cli(main)
