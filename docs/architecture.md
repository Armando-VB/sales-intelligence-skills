# Sales Intelligence Skills — Architecture

This repository defines 15 job-oriented **Agent Skills** for commercial and revenue analytics. It follows the open Agent Skills specification and is designed to work across AI platforms (Antigravity / Gemini, Claude, Codex, Cursor, and compatible CLI/IDE agents).

## 1. Design Principles

1. **Job-first, not paper-first.** Each skill maps to a distinct operational job a sales leader, RevOps team, or manager asks for (`sales-intelligence-forecast-call`, `sales-intelligence-pipeline-review`, `sales-intelligence-win-loss-analysis`, `sales-intelligence-quota-capacity-planning`, etc.), with explicit hand-off boundaries so skills do not overlap.
2. **Evidence-graded rules.** Every analytical rule carries an evidence grade (`A`, `B`, `C`, `D`, `M`, `X`) and domain tag (`S` sales, `O` other organizational, `L` laboratory). Descriptive claims and prescriptive claims are separated: observational evidence alone caps prescriptions at *"consider, as a hypothesis to test"* (see `shared/references/evidence-ladder.md`).
3. **Action-coupled outputs.** Every output closes with an **Action Contract**: a decision summary, a bounded table (<= 7 rows) of `If (observable cue) / Then / Owner / By / Check`, cited evidence, caveats, and decision-flipping inputs (see `shared/references/action-contract.md`).
4. **No invented numbers.** Scripts use standard-library Python only, accept `--input` and `--seed` where stochastic, emit deterministic JSON to stdout, and exit with code `2` on missing required fields. Until cross-skill number-binding tools (`render_numbers.py`, `number_trace.py`) are implemented, agents must report only user-supplied values and exact script JSON outputs.
5. **Self-contained distribution.** Maintainers edit shared material once in `shared/`, and `tools/sync_shared.py` vendors it into every `skills/<name>/` directory with a `SHARED.lock` SHA-256 manifest so any single skill folder or zip works standalone.

## 2. Shared Foundations (`shared/`)

- `shared/references/evidence-ladder.md` — grading rubric (`A/B/C/D/M/X`), domain tags (`S/O/L`), and descriptive vs. prescriptive caps.
- `shared/references/action-contract.md` — mandatory closing structure and mechanical validation rules enforced by `action_contract_check.py`.
- `shared/references/data-dictionary.md` — canonical tables (`opportunities`, `targets`, `reps`, `accounts`, `opportunity_snapshots`, `forecast_submissions`, `actuals`, `interventions`, `price_lines`, `activity_log`/`usage_log`, `series`) and derived fields.
- `shared/references/guardrails.md` — shared statistical and causal guardrails (survivorship, regression to the mean, Simpson's paradox, Wilson CIs and small-sample tiers, mutually exclusive reference classes, count vs. dollar weights, `opp_type` separation, Benjamini–Hochberg multiplicity control, first-differenced time series, counter-metrics, privacy).
- `shared/references/output-envelope.md` — JSON hand-off envelope so skills can optionally consume each other's outputs without tight coupling.
- `shared/references/cue-aliases.yaml` — canonical fields, events, and aliases accepted in Action Contract `If` cues.
- `shared/sicore/stats.py` — pure-Python statistical primitives (Wilson CI, Laplace posterior, sign test, exact binomial, Beta sampling, chi-square quantiles, t quantiles, Brier/Murphy decomposition, Fisher exact, Cohen's kappa, Benjamini–Hochberg).
- `shared/scripts/` — shared CLI scripts vendored into skills that reference them (`action_contract_check.py`, `coverage.py`, `fva.py`, `reference_class.py`).

## 3. Repository Layout

```text
SalesIntelligenceSkills/
├── README.md                     # Overview, status, install instructions, 15-skill catalog
├── AGENTS.md                     # Instructions for AI coding agents working in this repo
├── CONTRIBUTING.md               # Evidence policy, citation & skill checklists
├── LICENSE                       # MIT
├── bibliography/
│   ├── README.md                 # Verification status and grading rules
│   └── bibliography.yaml         # 70-entry bibliography with grades, domains, audit status
├── docs/
│   └── architecture.md           # This document
├── evals/
│   └── <skill>/evals.yaml        # Specified test prompts and acceptance criteria
├── fixtures/
│   └── forecast_call_q3_week7.json
├── shared/                       # Single source of truth (synced into skills/)
│   ├── references/
│   ├── scripts/
│   └── sicore/
├── skills/
│   └── <skill-name>/             # 15 self-contained Agent Skills
│       ├── SKILL.md              # Frontmatter + job, method, rules, guardrails (< 500 lines)
│       ├── SHARED.lock           # SHA-256 manifest of vendored shared files
│       ├── references/
│       │   ├── spec.md           # Detailed specification and test scenarios
│       │   └── shared/           # Vendored copies of shared/references/*
│       ├── scripts/              # Skill scripts + vendored shared scripts & sicore/
│       └── assets/               # Optional templates/codebooks/checklists (where referenced)
├── tests/                        # Pytest suite with golden values and property tests
└── tools/
    ├── sync_shared.py            # Vendors shared/ into skills/ (--check for CI drift)
    ├── lint_skill.py             # Structural and asset-reference lint across all skills
    ├── check_citations.py        # Bibliography structural check and unverified-entry report
    └── package_skills.py         # Packages each skills/<name>/ into dist/<name>.zip
```

## 4. Standard Composition Chains

Skills never call each other programmatically inside scripts; instead they compose via optional result envelopes (`references/shared/output-envelope.md`) and explicit hand-offs:

- **Weekly Forecast:** `sales-intelligence-crm-data-readiness` -> `sales-intelligence-forecast-call` -> `sales-intelligence-pipeline-review` -> `sales-intelligence-executive-sales-brief`
- **Quarter Close:** `sales-intelligence-forecast-accuracy-audit` -> `sales-intelligence-win-loss-analysis` -> `sales-intelligence-discount-leakage-analysis` -> `sales-intelligence-executive-sales-brief`
- **Annual Planning:** `sales-intelligence-quota-capacity-planning` <-> `sales-intelligence-incentive-plan-review` -> `sales-intelligence-sales-scorecard-design` -> `sales-intelligence-market-scenario-planning`

## 5. Script & Testing Conventions

- **Runtime:** Python 3.10+ standard library only in `skills/*/scripts/` and `shared/sicore/`.
- **CLI contract:** `--input <json|csv>` (plus explicit flags like `--seed`, `--cost-ratio`, `--what-if`), JSON written to stdout, exit code `2` on missing required fields (never silent defaults on required inputs).
- **CI checks:**
  ```bash
  python3 tools/sync_shared.py --check
  python3 tools/lint_skill.py
  python3 tools/check_citations.py
  python3 -m pytest -q tests
  ```

## 6. Road to v1.0 (Current Gaps in v0.1.0)

- Implement cross-skill scripts: `validate_schema.py`, `render_numbers.py`, `number_trace.py`, plus `assets/output-template.md` across the remaining 14 skills.
- Implement domain scripts for the 11 method-only skills and remaining scripts for `sales-intelligence-pipeline-review`, `sales-intelligence-forecast-accuracy-audit`, and `sales-intelligence-sales-adoption-diagnosis`.
- Verify the 24 `audit_status: added` entries in `bibliography/bibliography.yaml` and automate grade/wording-cap checks in `tools/check_citations.py` and `tools/lint_skill.py`.
- Add executable routing tests and automated eval runners for `evals/*/evals.yaml`.
