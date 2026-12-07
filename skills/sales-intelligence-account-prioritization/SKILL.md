---
name: sales-intelligence-account-prioritization
description: "Ranks existing customer accounts (or a target account list) for retention saves, expansion, cross-sell or coverage by the expected incremental value of acting, not by risk score or size alone, and designs a holdout test to prove it works. Use when someone asks \"which at-risk accounts should we save first?\", \"where should account managers spend time?\", \"prioritize our expansion targets\", \"rank accounts for this campaign\", \"help me rescue the Acme account\", \"which renewals are at risk?\", or \"our churn model flags 500 accounts - who do we call?\". Works at account level (health, usage, who to save). Not for reviewing a named open opportunity's stage, close date or slips, including renewals and expansions (use sales-intelligence-pipeline-review)."
---
# SalesIntelligence — Account prioritization

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`. Not yet implemented: `clv_simple.py`, `holdout_size.py`, `number_trace.py`, `prioritize.py`, `render_numbers.py`, `uplift_by_segment.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** Decide where an intervention changes outcomes the most, and prove it with a holdout.

**Method.**
1. Define the **intervention**, its capacity (e.g. 60 CSM calls a month), the **outcome** (renewal, expansion $), and the horizon.
2. **Evidence tier:**
   - **Tier U (uplift):** past interventions with *random* assignment exist. `uplift_by_segment.py` estimates the treated − control outcome per segment with CIs and ranks segments by uplift × value.
   - **Tier R (risk-value only):** there is no randomised history. Rank by risk × value with `prioritize.py`, but **label the ranking "not uplift-based"** and say why it can misallocate.
   - In both tiers, add a holdout design.
3. **Value:** `clv_simple.py` gives a retention-based customer value with explicit margin, retention and discount-rate inputs (M given assumptions). Tenure is *not* used as a proxy for value.
4. **Holdout design** with `holdout_size.py`: two-proportion power calculation for the minimum detectable uplift, using the user's base rate, α = 0.05 and power 0.8 (X defaults).
5. **Single-account mode ("rescue Acme"):**
   - account facts and risk signals from the data;
   - what similar accounts did after a similar intervention (if Tier U), otherwise the uplift caveat;
   - an account action plan as If-Then.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Targeting the highest-risk customers can be ineffective; target those most *responsive* to the intervention (uplift) | Ascarza (2018) | B·O |
| Churn-model method choices materially change predictive performance | Neslin et al. (2006) | B·O |
| Long-tenure customers are not automatically the most profitable | Reinartz & Kumar (2000) | B·O |
| Customer-value modelling approaches | Gupta et al. (2006) | C·O (review) |
| Power and holdout arithmetic | Standard | M |
| α, power defaults; capacity cut-offs | Convention | X |

**Minimum input.** An account list with account_id, value (ARR or margin), and a risk or propensity score *or* the signals to build a simple one. **Better:** an `interventions` table with assignment type and outcomes.

**Output.**
1. Ranked list (top N = capacity) with tier label.
2. Value and uplift columns with CIs.
3. Holdout design (size, allocation, duration).
4. Single-account plan (if asked).
5. Action contract.

**Scripts.** `uplift_by_segment.py`, `prioritize.py`, `clv_simple.py`, `holdout_size.py`. Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Never calls a risk ranking a save list without the uplift caveat.
- Refuses to use protected attributes for targeting.
- Requires a holdout when the user plans to scale.
- Does not invent risk signals not present in the data.

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
