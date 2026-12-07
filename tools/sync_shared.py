#!/usr/bin/env python3
"""Vendor shared/ into every skill folder so each skill is self-contained.

  shared/references/cue-aliases.yaml -> shared/scripts/cue_aliases.json
  shared/references/*  -> skills/<name>/references/shared/
  shared/sicore/*.py   -> skills/<name>/scripts/sicore/
  shared/scripts/<x>.py named in SKILL.md + action_contract_check.py + cue_aliases.json -> skills/<name>/scripts/
Writes skills/<name>/SHARED.lock (sha256 per vendored file).
--check exits 1 if any vendored file differs from shared/ (CI drift check).
"""
import hashlib
import json
import os
import re
import shutil
import sys
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SH = os.path.join(ROOT, "shared")
check = "--check" in sys.argv
sha_bytes = lambda b: hashlib.sha256(b).hexdigest()
sha = lambda p: sha_bytes(open(p, "rb").read())

cue_yaml_path = os.path.join(SH, "references", "cue-aliases.yaml")
cue_json_path = os.path.join(SH, "scripts", "cue_aliases.json")
cue_data = yaml.safe_load(open(cue_yaml_path, encoding="utf-8"))
cue_json_bytes = (json.dumps(cue_data, indent=2, sort_keys=True) + "\n").encode("utf-8")

drift = []
if check:
    if not os.path.exists(cue_json_path) or sha(cue_json_path) != sha_bytes(cue_json_bytes):
        drift.append("shared/scripts/cue_aliases.json (stale vs cue-aliases.yaml)")
else:
    open(cue_json_path, "wb").write(cue_json_bytes)

for name in sorted(os.listdir(os.path.join(ROOT, "skills"))):
    sd = os.path.join(ROOT, "skills", name)
    md = open(os.path.join(sd, "SKILL.md"), encoding="utf-8").read()
    wanted = set(re.findall(r"`([a-z_]+\.py)`", md)) | {"action_contract_check.py", "cue_aliases.json"}
    pairs = []
    for f in sorted(os.listdir(os.path.join(SH, "references"))):
        pairs.append((f"references/{f}", f"references/shared/{f}"))
    for f in sorted(os.listdir(os.path.join(SH, "sicore"))):
        if f.endswith(".py"):
            pairs.append((f"sicore/{f}", f"scripts/sicore/{f}"))
    for f in sorted(os.listdir(os.path.join(SH, "scripts"))):
        if f in wanted:
            pairs.append((f"scripts/{f}", f"scripts/{f}"))
    lock = []
    for src, dst in pairs:
        s, d = os.path.join(SH, src), os.path.join(sd, dst)
        if check:
            if not os.path.exists(d) or sha(s) != sha(d):
                drift.append(f"{name}/{dst}")
        else:
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copyfile(s, d)
        lock.append(f"{sha(s)}  {dst}")
    if not check:
        open(os.path.join(sd, "SHARED.lock"), "w", encoding="utf-8").write("\n".join(sorted(lock)) + "\n")

if check and drift:
    print("DRIFT:\n" + "\n".join(drift))
    sys.exit(1)
print("ok" if check else "synced")
