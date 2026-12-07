# Contributing

Contributions are welcome via Pull Requests and require maintainer review before merging.

## How to contribute (Pull Requests)

1. **Fork** the repository and create a feature branch from `main`.
2. **Make your changes** following the rules below and complete the checklist in `.github/PULL_REQUEST_TEMPLATE.md`.
3. **Open a Pull Request** against `main`. Direct pushes to `main` are blocked; all changes require passing CI checks (`sync_shared.py --check`, `lint_skill.py`, `check_citations.py`, `pytest`) and explicit maintainer (`@Armando-VB`) approval via `.github/CODEOWNERS`.

## Repository Rules

1. **Evidence first.** Every rule in a skill carries a grade and domain tag (`shared/references/evidence-ladder.md`). Observational evidence caps a *prescriptive* rule at "consider, as a hypothesis to test".
2. **Adding a citation.** Add it to `bibliography/bibliography.yaml` with `audit_status: added` and fill `checked_on` only after you have verified the DOI or publisher record. Never fill a number from memory.
3. **Edit shared content once** in `shared/`, then run `python3 tools/sync_shared.py`. CI fails on drift.
4. **Adding a skill** passes the job test (see `docs/architecture.md`): one distinct job, directory and `name` prefixed with `sales-intelligence-<job>` (`[a-z0-9-]{1,64}`), a requester-language description (<= 1024 chars), body < 500 lines, 3 positive prompts, and one boundary prompt.
5. **Scripts**: standard library only, JSON to stdout, `--seed` for any randomness, exit code 2 on missing required fields, and a pytest golden test.
6. Run before pushing:
   ```bash
   python3 tools/sync_shared.py --check && python3 tools/lint_skill.py && python3 tools/check_citations.py && python3 -m pytest -q tests
   ```
