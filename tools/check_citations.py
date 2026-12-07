#!/usr/bin/env python3
"""Check bibliography.yaml: unique keys, valid grades, and report unverified entries.
Exit 1 on structural errors. 'added' entries are reported (not failed) until verified."""
import os, sys, yaml
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = yaml.safe_load(open(os.path.join(ROOT, "bibliography", "bibliography.yaml"), encoding="utf-8"))
keys, errs = set(), []
for e in d["entries"]:
    if e["key"] in keys: errs.append("duplicate key " + e["key"])
    keys.add(e["key"])
    if e["grade"] not in "ABCDMX": errs.append("bad grade " + e["key"])
    if e["domain"] not in ("", "S", "O", "L"): errs.append("bad domain " + e["key"])
un = [e["key"] for e in d["entries"] if e["audit_status"] == "added"]
print(f"{len(keys)} entries; {len(un)} still unverified (audit_status=added)")
print("\n".join(errs) or "citations ok"); sys.exit(1 if errs else 0)
