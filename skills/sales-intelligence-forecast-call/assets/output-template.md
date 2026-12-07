# Forecast Call Output Template

> **Usage note:** Fill placeholders from `forecast_range.py`, `commit_check.py`, `reference_class.py`, `coverage.py`, `fva.py`, and `calibration.py` JSON outputs (or user-supplied inputs). When `inputs.mode` is `"summary"`, always show both the Reference-Class run (floor) and Size-Advantage Sensitivity run (ceiling) side by side. Never invent numbers not returned by a script or supplied by the user.

## Decision summary

- **Current position:** Closed-to-date `{{inputs.closed_to_date}}` against target `{{inputs.target}}` (week `{{inputs.period_week}}`).
- **Forecast bracket / headline:** Reference-class P50 `{{results.reference_class.p50}}` (`P(>= target)` = `{{results.reference_class.p_ge_target}}`); Size-sensitivity P50 `{{results.size_sensitivity.p50}}` (`P(>= target)` = `{{results.size_sensitivity.p_ge_target}}`). *(In single-run modes such as `snapshot` or `summary-moments`, report the single headline P50 and range.)*
- **Recommended call & confidence:** `{{results.recommended_call}}` — `{{results.robustness_verdict}}`.

## Range table

| Model / Sensitivity | EV (Open) | SD | P10 | P50 | P90 | P(>= Target) | Cost-Ratio Call |
|---|---|---|---|---|---|---|---|
| Reference-class (count-based) | `{{results.reference_class.ev_open}}` | `{{results.reference_class.sd}}` | `{{results.reference_class.p10}}` | `{{results.reference_class.p50}}` | `{{results.reference_class.p90}}` | `{{results.reference_class.p_ge_target}}` | `{{results.reference_class.loss_call}}` |
| Size-advantage sensitivity | `{{results.size_sensitivity.ev_open}}` | `{{results.size_sensitivity.sd}}` | `{{results.size_sensitivity.p10}}` | `{{results.size_sensitivity.p50}}` | `{{results.size_sensitivity.p90}}` | `{{results.size_sensitivity.p_ge_target}}` | `{{results.size_sensitivity.loss_call}}` |
| Common-shock sensitivity (`S = 0.5`) | `{{results.common_shock.ev_open}}` | `{{results.common_shock.sd}}` | `{{results.common_shock.p10}}` | `{{results.common_shock.p50}}` | `{{results.common_shock.p90}}` | `{{results.common_shock.p_ge_target}}` | — |

*(Include submitted calls with `P(>= submitted call)` under each active run.)*

## Commit stress table

| Metric | Amount | Share of Commit Total |
|---|---|---|
| Committed deals total | `{{results.commit.total}}` | 100% |
| Model EV of committed deals (reference class) | `{{results.commit.ev_reference}}` | `{{results.commit.ev_reference_share}}` |
| Model EV of committed deals (size sensitivity) | `{{results.commit.ev_sensitivity}}` | `{{results.commit.ev_sensitivity_share}}` |
| Historical commit realisation (if available) | `{{results.commit.ev_realisation}}` | `{{results.commit.realisation_share}}` |

## Concentration and number-moving deals

- **Top-3 EV share:** `{{results.concentration.top3_share}}` (`{{results.concentration.top3}}`). Flag if > 40%.
- **Top variance-driving deals (max 5):**

| Deal ID | Stage | Amount | Class | Share of Variance | What-If Impact (`--what-if`) |
|---|---|---|---|---|---|
| `{{deal.deal_id}}` | `{{deal.stage}}` | `{{deal.amount}}` | `{{deal.class}}` | `{{deal.variance_share}}` | `{{deal.what_if}}` |

## Recommended call and rationale

- **Recommended call:** state floor/ceiling (bracket mode) or P50/critical-fractile call (single-run mode), cost ratio used (if supplied), and decision-robustness verdict against the user's target/submitted call.
- **Calibration & FVA check:** report backtest coverage (`k` of `n` inside P10–P90, Wilson CI), dispersion `T` vs chi-square 95% band, bias interval, and FVA deltas (`model`, `rep`, `manager`) if history was supplied.

## Actions

| # | If (observable cue) | Then | Owner | By | Check |
|---|---|---|---|---|---|
| 1 | `<field/event + threshold>` | `<specific action>` | `<single role or name>` | `<date or valid cadence>` | `<verification artifact>` |

## Evidence

- List each rule applied (`rule -> source -> grade·domain; Local: statistic, n, p or CI`).

## Assumptions & data caveats

- Input mode (`summary`, `summary-moments`, `snapshot`, or degraded), independence assumption vs common-shock sensitivity, any `low-n` or `unscored` classes, and any unimplemented tools.

## What would change this

- List the 1–3 inputs (e.g., deal-level snapshot rows, specific deal stage progression via `--what-if`, cost ratio) that would flip the recommended call.
