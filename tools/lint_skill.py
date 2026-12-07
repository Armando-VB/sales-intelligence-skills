#!/usr/bin/env python3
"""Structural lint for every skill (release checklist, docs/architecture.md)."""
import os, re, sys, yaml
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = []
for name in sorted(os.listdir(os.path.join(ROOT, "skills"))):
    p = os.path.join(ROOT, "skills", name, "SKILL.md")
    t = open(p, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S)
    if not m: bad.append(f"{name}: no frontmatter"); continue
    fm = yaml.safe_load(m.group(1)); body = m.group(2)
    if fm.get("name") != name or not re.fullmatch(r"[a-z0-9-]{1,64}", name): bad.append(f"{name}: bad name")
    if not (0 < len(fm.get("description", "")) <= 1024): bad.append(f"{name}: description length")
    if len(body.splitlines()) >= 500: bad.append(f"{name}: body >= 500 lines")
    for sec in ("**Job.**", "**Method", "**Guardrails.**"):
        if sec not in body: bad.append(f"{name}: missing {sec}")
    for ref in re.findall(r"`references/([\w./-]+\.md)`", body):
        if not os.path.exists(os.path.join(ROOT, "skills", name, "references", ref)): bad.append(f"{name}: dangling reference {ref}")
    for asset in re.findall(r"`assets/([\w./-]+\.md)`", body):
        if not os.path.exists(os.path.join(ROOT, "skills", name, "assets", asset)): bad.append(f"{name}: dangling asset {asset}")
print("\n".join(bad) or "lint ok"); sys.exit(1 if bad else 0)
