# Sales Intelligence Skills

Fifteen AI-agnostic **Agent Skills** for commercial and revenue analytics (forecast calls, pipeline review, win/loss analysis, quota and capacity planning, incentives, coaching, and more). Each skill is built around a **concrete job a sales leader asks for**, grades every rule by the strength of its evidence, and closes every output with an **action contract** (`If / Then / Owner / By / Check`).

Built to follow the open [Agent Skills](https://agentskills.io) format so every skill works cleanly across **Antigravity / Gemini**, **Claude**, **Codex**, **Cursor**, and compatible agent runtimes.

## Status: v0.1.2

| Part | State |
|---|---|
| 15 `SKILL.md` specifications, descriptions, methods, rule tables, guardrails, and vendored `shared/` | Complete and validated by `tools/lint_skill.py` (including CLI flag alignment) and `tools/sync_shared.py --check` |
| `sales-intelligence-forecast-call` scripts (`validate_schema`, `reference_class`, `forecast_range` with Monte Carlo fallback & `opp_type` separation, `commit_check`, `coverage`, `fva`, `calibration`) and cross-skill `action_contract_check` | **Implemented and tested; 64 pytest tests pass** against golden values (e.g. `P(>= $4.2M) = 0.2748`), robustness edge cases, Monte Carlo scaling, and real Salesforce/HubSpot CSV exports |
| Remaining planned scripts (number binding/trace, deal-level logistic size models, other skills' domain scripts) | **Not yet implemented.** Each `SKILL.md` lists implemented vs. pending scripts/flags and refuses to invent outputs for missing tools |
| Evals | Test cases are specified in `evals/<skill>/evals.yaml` but **not yet executed**; routing evals not yet written |
| Bibliography | 70 entries; **24 are marked `added` and unverified** against DOI/publisher records |
| Fixtures | Synthetic data chosen to be realistic, not empirical findings |

## Skills

| Skill | Job | Tested Scripts |
|---|---|---|
| `sales-intelligence-account-prioritization` | Ranks existing customer or target accounts for retention saves, expansion, or coverage by expected incremental value per touch | `action_contract_check.py` (method-only) |
| `sales-intelligence-crm-data-readiness` | Audits CRM and opportunity exports for fitness for a specific sales analysis (forecasting, pipeline review, win/loss, quota planning, coaching) | `validate_schema.py`, `action_contract_check.py` |
| `sales-intelligence-discount-leakage-analysis` | Quantifies price realization and discount leakage from list price to invoice to pocket price, plus dispersion across reps, segments, and timing | `action_contract_check.py` (method-only) |
| `sales-intelligence-executive-sales-brief` | Turns analysis envelopes or tables into a decision-ready executive brief, QBR narrative, or chart specification with explicit uncertainty | `action_contract_check.py` (method-only) |
| `sales-intelligence-forecast-accuracy-audit` | Audits historical forecast accuracy, bias, calibration, and Forecast Value Added (FVA) at every human and statistical step | `fva.py`, `action_contract_check.py` |
| `sales-intelligence-forecast-call` | Produces the current-period bookings forecast call as a probability distribution (`P10`/`P50`/`P90`), stress-tests commit, and isolates number-moving deals | `validate_schema.py`, `reference_class.py`, `forecast_range.py`, `commit_check.py`, `coverage.py`, `fva.py`, `calibration.py`, `action_contract_check.py` |
| `sales-intelligence-incentive-plan-review` | Reviews sales compensation and incentive plans for misaligned rewards, threshold gaming, period-end discounting spikes, and payout cost | `action_contract_check.py` (method-only) |
| `sales-intelligence-market-scenario-planning` | Builds decision-anchored scenarios for external shocks or uncertainties with payoff matrices and observable signpost triggers | `action_contract_check.py` (method-only) |
| `sales-intelligence-pipeline-review` | Inspects open pipeline for mix-adjusted coverage, stalled/aging deals, pushed close dates, variance concentration, and weekly creation targets | `coverage.py`, `reference_class.py`, `action_contract_check.py` |
| `sales-intelligence-quota-capacity-planning` | Models sales capacity, hiring timing with ramp and attrition, quota allocation, and attainment distribution checks against revenue targets | `action_contract_check.py` (method-only) |
| `sales-intelligence-rep-coaching-plan` | Diagnoses a rep or team performance gap from funnel conversion data against peers, tests for regression to the mean, and structures coaching hypotheses | `action_contract_check.py` (method-only) |
| `sales-intelligence-run-rate-sales-forecast` | Forecasts product, territory, channel, or SKU demand from historical time series (SBC classification, Croston/SBA, MASE backtests) when no deal pipeline exists | `action_contract_check.py` (method-only) |
| `sales-intelligence-sales-adoption-diagnosis` | Diagnoses low CRM, process, or tool adoption using COM-B, Behaviour Change Wheel interventions, and before/after measurement design | `action_contract_check.py` (method-only) |
| `sales-intelligence-sales-scorecard-design` | Designs decision-driven sales scorecards and OKRs pairing leading and lagging metrics with anti-gaming counter-metrics and single owners | `action_contract_check.py` (method-only) |
| `sales-intelligence-win-loss-analysis` | Analyses won, lost, and no-decision deals with Wilson CIs, Benjamini–Hochberg multiplicity control, mix adjustment, and bias-flagged loss coding | `validate_schema.py`, `action_contract_check.py` |

## Install

Each folder in `skills/` is self-contained (shared references, `sicore`, and shared scripts are vendored inside each skill). Copy one or all folders into your agent's skills directory:

- **Antigravity / Gemini:** copy `skills/<name>` into `<workspace>/.agent/skills/` or `~/.gemini/antigravity/skills/`.
- **Claude Code / Claude.ai:** copy `skills/<name>` into `.claude/skills/`, or run `python3 tools/package_skills.py` and upload the zips from `dist/`.
- **Codex / Cursor / Open Agent Skills:** copy `skills/<name>` into `.agents/skills/` (or your client's configured skills path).

## Develop

```bash
pip install pytest pyyaml
python3 tools/sync_shared.py          # vendor shared/ into skills/
python3 tools/lint_skill.py && python3 tools/check_citations.py
python3 -m pytest -q tests
python3 skills/sales-intelligence-forecast-call/scripts/forecast_range.py --input fixtures/forecast_call_q3_week7.json --cost-ratio 2
```

## Evidence policy

Rules carry grades `A/B/C/D/M/X` and domains `S/O/L`. Descriptive and prescriptive claims are separated, and observational evidence never supports more than *"consider, as a hypothesis to test"*. See [`shared/references/evidence-ladder.md`](shared/references/evidence-ladder.md) and [`bibliography/README.md`](bibliography/README.md).

## Docs

- [`docs/architecture.md`](docs/architecture.md) — design principles, shared foundations, repository layout, composition chains, and v1.0 roadmap
- [`AGENTS.md`](AGENTS.md) — guide for AI agents working in this repository
- [`CONTRIBUTING.md`](CONTRIBUTING.md) — evidence, citation, skill, and script guidelines

License: [MIT](LICENSE).
