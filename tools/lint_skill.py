#!/usr/bin/env python3
"""Structural and CLI-flag lint for every skill (release checklist, docs/architecture.md)."""
import os
import re
import sys
import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bad = []

for name in sorted(os.listdir(os.path.join(ROOT, "skills"))):
    p = os.path.join(ROOT, "skills", name, "SKILL.md")
    t = open(p, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n(.*)", t, re.S)
    if not m:
        bad.append(f"{name}: no frontmatter")
        continue
    fm = yaml.safe_load(m.group(1))
    body = m.group(2)
    if fm.get("name") != name or not re.fullmatch(r"[a-z0-9-]{1,64}", name):
        bad.append(f"{name}: bad name")
    if not (0 < len(fm.get("description", "")) <= 1024):
        bad.append(f"{name}: description length")
    if len(body.splitlines()) >= 500:
        bad.append(f"{name}: body >= 500 lines")
    for sec in ("**Job.**", "**Method", "**Guardrails.**"):
        if sec not in body:
            bad.append(f"{name}: missing {sec}")
    for ref in re.findall(r"`references/([\w./-]+\.md)`", body):
        if not os.path.exists(os.path.join(ROOT, "skills", name, "references", ref)):
            bad.append(f"{name}: dangling reference {ref}")
    for asset in re.findall(r"`assets/([\w./-]+\.md)`", body):
        if not os.path.exists(os.path.join(ROOT, "skills", name, "assets", asset)):
            bad.append(f"{name}: dangling asset {asset}")

    # CLI flag alignment check: any --flag presented in SKILL.md (outside Not yet implemented lists)
    # must exist in argparse add_argument() calls in skills/<name>/scripts/*.py
    unimpl_scripts = set()
    m_us = re.search(r"Not yet implemented(?: scripts)?:\s*([^\n.]+(?:\.py[^\n.]*)*)", body)
    if m_us:
        unimpl_scripts = set(re.findall(r"`([a-z0-9_]+\.py)`", m_us.group(1)))

    unimpl_flags = set()
    m_uf = re.search(r"Not yet implemented flags:\s*([^\n.]+)", body)
    if m_uf:
        unimpl_flags = set(re.findall(r"`(--[a-z][a-z0-9-]*)`", m_uf.group(1)))

    impl_flags = set()
    scripts_dir = os.path.join(ROOT, "skills", name, "scripts")
    if os.path.isdir(scripts_dir):
        for fn in os.listdir(scripts_dir):
            if fn.endswith(".py"):
                stxt = open(os.path.join(scripts_dir, fn), encoding="utf-8").read()
                for arg_call in re.findall(r"add_argument\(([^)]+)\)", stxt, re.S):
                    impl_flags.update(re.findall(r"""['"](--[a-z][a-z0-9-]*)['"]""", arg_call))

    # Ignore flags inside inline code spans tied to an unimplemented script (`simple_forecasts.py --intervals`)
    scrubbed = re.sub(
        r"`([a-z0-9_]+\.py)\s+[^`]*`",
        lambda mo: "" if mo.group(1) in unimpl_scripts else mo.group(0),
        body,
    )
    # Also ignore the Planned v0.2 flags sentence if present
    scrubbed = re.sub(r"(?:Not yet implemented|Planned v0\.\d+)[^\n]*", "", scrubbed)
    mentioned_flags = set(re.findall(r"(?<![a-zA-Z0-9-])(--[a-z][a-z0-9-]*)", scrubbed))
    missing_flags = sorted(mentioned_flags - impl_flags - unimpl_flags)
    if missing_flags:
        bad.append(f"{name}: SKILL.md mentions unimplemented flags outside pending list: {missing_flags}")

print("\n".join(bad) or "lint ok")
sys.exit(1 if bad else 0)
