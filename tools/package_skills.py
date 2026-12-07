#!/usr/bin/env python3
"""Zip each skills/<name>/ into dist/<name>.zip (run tools/sync_shared.py first)."""
import os, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
for n in sorted(os.listdir(os.path.join(ROOT, "skills"))):
    shutil.make_archive(os.path.join(ROOT, "dist", n), "zip", os.path.join(ROOT, "skills"), n)
    print("packaged", n)
