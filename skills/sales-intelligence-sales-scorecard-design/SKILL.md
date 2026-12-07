---
name: sales-intelligence-sales-scorecard-design
description: "Designs the metric system for a sales team: which decisions each metric serves, leading and lagging indicators paired with counter-metrics that expose gaming, exact definitions, a single owner and a review cadence (weekly, monthly, quarterly), including OKRs. Use when someone asks \"what KPIs should my sales team track?\", \"design a sales dashboard / scorecard\", \"we track 40 metrics and nobody acts on them\", \"set OKRs for the sales org\", \"what should our weekly sales meeting look at?\". Not for presenting results already computed (use sales-intelligence-executive-sales-brief)."
---
# SalesIntelligence — Sales scorecard design

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`. Not yet implemented: `lead_lag_check.py`, `metric_spec_lint.py`, `number_trace.py`, `render_numbers.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** Define what to measure, for which decision, owned by whom, and reviewed when.

**Method.**
1. **Decision inventory**: list the recurring decisions per role (rep, manager, VP, RevOps, Finance) with their cadence.
2. For each decision, define one **lagging** outcome, ≤ 2 **leading** indicators with an explicit hypothesised mechanism, and one **counter-metric** that exposes gaming of the leading indicator.
3. Write a **definition card** per metric: formula, canonical fields (`references/shared/data-dictionary.md`), grain, filters, owner (one), threshold for action, cadence, and the If-Then that fires at the threshold.
4. **Lead-lag check** with `lead_lag_check.py` (if history exists), built so that trending series cannot fake an association (`references/shared/guardrails.md`). For each leading–lagging pair it takes first differences, computes the Spearman correlation at lags 0 to L (L ≤ 2, X), an exact permutation p-value with a Bonferroni correction over the lags, and a bootstrap CI (block length 2, X). With fewer than 12 differenced pairs it refuses ("not testable: 7 pairs < 12"), shows the two series, and asks for a finer grain (weekly or monthly activity and pipeline from the same CRM) rather than correlating a handful of quarters. The result is labelled "association, not cause" and a test is proposed.
5. **Load check:** ≤ 7 metrics per role view (X). Metrics with no decision are removed.
6. **Cadence:** weekly (leading), monthly (forecast quality, price), quarterly (outcomes, OKRs), with progress recorded and visible.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Balance financial (lagging) measures with operational drivers | Kaplan & Norton (1992), practitioner article without disclosed data | D·O |
| Rewarded measures get gamed, so pair each with a counter-metric | Kerr (1975); Campbell (1979) | C·O |
| Monitoring progress improves goal attainment, more so when recorded or public | Harkin et al. (2016) | A·L |
| Two trending series correlate spuriously; use differences | Granger & Newbold (1974) | B·O |
| Specific goals beat vague goals | Mento, Steel & Karren (1987) | A·O |
| Every metric must serve a decision | Brynjolfsson et al. (2011) | C·O (working paper; correlational) |
| ≤ 7 metrics per view; single owner | Convention | X |
| Unverified vendor OKR multipliers (e.g., 3.8×) | Unverified claim | **Excluded** |

**Minimum input.** Team structure, roles and the decisions they make (from the user's description). **Better:** a current metric list and 4+ periods of history.

**Output.**
1. Decision → metric map.
2. Metric definition cards (template in `assets/metric-card.md`).
3. Cadence calendar.
4. Removed-metrics list with reasons.
5. Lead-lag table.
6. Action contract.

**Scripts.** `lead_lag_check.py`, `metric_spec_lint.py` (checks each card for formula, fields, owner, threshold, cadence, counter-metric). Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Never calls a leading indicator "causal" without a test.
- Refuses to cite the unverified OKR statistics.
- Flags activity counts (calls, emails) that have no tested link to outcomes as *vanity unless tested*.

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
