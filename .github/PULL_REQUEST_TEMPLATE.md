## Summary

<!-- Briefly describe what this PR changes and why. -->

## Type of change

- [ ] New script or bug fix in `skills/*/scripts/` or `shared/`
- [ ] Skill method, guardrails, or template update (`SKILL.md`, `references/`, `assets/`)
- [ ] Bibliography verification or new citation (`bibliography/bibliography.yaml`)
- [ ] Evals or test coverage (`evals/`, `tests/`, `fixtures/`)
- [ ] Documentation only (`README.md`, `docs/`, `CONTRIBUTING.md`)

## Verification checklist

Run locally before requesting review:

- [ ] `python3 tools/sync_shared.py --check` passes (`ok`)
- [ ] `python3 tools/lint_skill.py` passes (`lint ok`)
- [ ] `python3 tools/check_citations.py` passes (`citations ok`)
- [ ] `python3 -m pytest -q tests` passes

## Evidence & guardrail compliance

- [ ] Every new or modified analytical rule carries an evidence grade (`A/B/C/D/M/X`) and domain (`S/O/L`)
- [ ] Observational evidence is not turned into causal prescriptions (proposes a test or holdout instead)
- [ ] Scripts use Python standard library only, emit JSON to stdout, support `--seed` if stochastic, and exit `2` on missing required fields
- [ ] Shared content was edited under `shared/` (not directly inside `skills/<name>/references/shared/` or `scripts/sicore/`) and synced via `python3 tools/sync_shared.py`
