# AGENTS.md

Repository instructions for AI coding and analytical agents working on **Sales Intelligence Skills**.

## Overview

This repository contains 15 self-contained Agent Skills under `skills/`, built from a shared source of truth in `shared/` and a bibliography in `bibliography/bibliography.yaml`.

## Working Rules

1. **Single source of truth (`shared/`).** Never edit files inside `skills/<name>/references/shared/` or `skills/<name>/scripts/sicore/` directly. Edit under `shared/` and run:
   ```bash
   python3 tools/sync_shared.py
   ```
   CI fails on any drift between `shared/` and vendored copies (`SHARED.lock`).
2. **Evidence discipline.** Every analytical rule carries an evidence grade (`A/B/C/D/M/X`) and domain tag (`S/O/L`) per `shared/references/evidence-ladder.md`. Do not turn correlational findings into causal prescriptions; propose a test or holdout instead.
3. **Never invent numbers or script outputs.**
   - When a skill lists implemented scripts under `skills/<name>/scripts/`, run them with `python3` and report their exact JSON output.
   - When a referenced script is not yet implemented, state clearly that the automated step is unavailable, apply the qualitative method from `SKILL.md`, and report only user-supplied figures or outputs from implemented scripts.
4. **Script conventions.** New scripts must use Python standard library only, read `--input`, accept `--seed` for any stochasticity, output JSON to stdout, exit with code `2` on missing required fields, and include a pytest golden test in `tests/`.
5. **Skill boundaries.** Keep `SKILL.md` frontmatter `name` equal to directory name (`sales-intelligence-<job>`, matching `[a-z0-9-]{1,64}`), `description <= 1024` chars, body `< 500` lines, and verify any `references/*.md` or `assets/*.md` links exist.

## Mandatory Verification Before Finishing

```bash
python3 tools/sync_shared.py --check
python3 tools/lint_skill.py
python3 tools/check_citations.py
python3 -m pytest -q tests
```
