"""Input loading, schema checks, and standardized exit-code-2 CLI error handling."""
from __future__ import annotations
import json
import math
import sys
from typing import Callable, Sequence


class InputValidationError(Exception):
    """Raised when required input files or fields are missing or invalid."""

    def __init__(self, message: str, missing: Sequence[str] = ()) -> None:
        super().__init__(message)
        self.message = message
        self.missing = list(missing)


def load_json_input(path: str, required: Sequence[str] = ()) -> dict:
    """Load a JSON object from *path* and ensure all *required* keys are present and non-null."""
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
    except FileNotFoundError as exc:
        raise InputValidationError(f"input file not found: {path}", missing=[path]) from exc
    except OSError as exc:
        raise InputValidationError(f"cannot read input file: {path} ({exc})") from exc
    except json.JSONDecodeError as exc:
        raise InputValidationError(f"invalid JSON in {path}: {exc}") from exc

    if not isinstance(data, dict):
        raise InputValidationError("input JSON root must be an object")

    missing = [k for k in required if k not in data or data[k] is None]
    if missing:
        raise InputValidationError("missing required fields", missing=missing)
    return data


def require_deal_fields(deals: object, fields: Sequence[str] = ("id", "stage", "amount")) -> list[dict]:
    """Validate that *deals* is a list of dicts with non-null *fields* and valid non-negative numeric amounts."""
    if not isinstance(deals, list):
        raise InputValidationError("deals must be a list", missing=["deals"])

    missing: list[str] = []
    seen_ids: set[str] = set()
    dups: list[str] = []
    for idx, d in enumerate(deals):
        if not isinstance(d, dict):
            raise InputValidationError(f"deal at index {idx} must be an object")
        for f in fields:
            if f not in d or d[f] is None or (isinstance(d[f], str) and not d[f].strip()):
                missing.append(f"deals[{idx}].{f}")
        if "id" in fields and d.get("id") is not None:
            did = str(d["id"]).strip()
            if did:
                if did in seen_ids and did not in dups:
                    dups.append(did)
                seen_ids.add(did)
        if "amount" in fields and "amount" in d and d["amount"] is not None:
            amt = d["amount"]
            if isinstance(amt, bool) or not isinstance(amt, (int, float)) or not math.isfinite(amt) or amt < 0:
                raise InputValidationError(f"deals[{idx}].amount must be a finite non-negative number")

    if missing:
        raise InputValidationError("missing required deal fields", missing=missing)
    if dups:
        raise InputValidationError(f"duplicate deal id(s): {', '.join(dups)}")
    return deals


def run_cli(main_fn: Callable[[], None]) -> None:
    """Execute *main_fn*, emitting structured JSON error to stderr and exiting 2 on InputValidationError."""
    try:
        main_fn()
    except InputValidationError as err:
        sys.stderr.write(json.dumps({"error": err.message, "missing": err.missing}, indent=2) + "\n")
        sys.exit(2)
