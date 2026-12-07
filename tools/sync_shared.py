#!/usr/bin/env python3
"""Vendor shared/ into every skill folder so each skill is self-contained.

  shared/references/*  -> skills/<name>/references/shared/
  shared/sicore/*.py   -> skills/<name>/scripts/sicore/
  shared/scripts/<x>.py named in SKILL.md -> skills/<name>/scripts/
Writes skills/<name>/SHARED.lock (sha256 per vendored file).
--check exits 1 if any vendored file differs from shared/ (CI drift check).
"""
import hashlib, os, re, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SH = os.path.join(ROOT, "shared")
check = "--check" in sys.argv
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
drift = []
for name in sorted(os.listdir(os.path.join(ROOT, "skills"))):
    sd = os.path.join(ROOT, "skills", name)
    md = open(os.path.join(sd, "SKILL.md"), encoding="utf-8").read()
    wanted = set(re.findall(r"`([a-z_]+\.py)`", md)) | {"action_contract_check.py"}
    pairs = []
    for f in os.listdir(os.path.join(SH, "references")):
        pairs.append((f"references/{f}", f"references/shared/{f}"))
    for f in os.listdir(os.path.join(SH, "sicore")):
        if f.endswith(".py"):
            pairs.append((f"sicore/{f}", f"scripts/sicore/{f}"))
    for f in os.listdir(os.path.join(SH, "scripts")):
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
        open(os.path.join(sd, "SHARED.lock"), "w").write("\n".join(sorted(lock)) + "\n")
if check and drift:
    print("DRIFT:\n" + "\n".join(drift)); sys.exit(1)
print("ok" if check else "synced")
