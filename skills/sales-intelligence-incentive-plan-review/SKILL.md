---
name: sales-intelligence-incentive-plan-review
description: "Reviews a sales compensation or incentive plan for misaligned rewards and gaming risk: accelerators, caps, decelerators, quarterly vs annual quotas, SPIFFs, bonuses, clawbacks, and their effect on deal timing, discounting and forecast honesty; simulates payouts on historical deals. Use when someone asks \"review our comp plan\", \"are our accelerators too steep?\", \"reps are pushing deals into next quarter / sandbagging - is it the plan?\", \"should we cap commissions?\", \"design a SPIFF\", or \"what behaviour will this plan drive?\". Not legal, tax or payroll advice. Not for setting quota amounts (use sales-intelligence-quota-capacity-planning)."
---
# SalesIntelligence — Incentive plan review

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`. Not yet implemented: `discount_by_period_week.py`, `number_trace.py`, `payout_simulator.py`, `period_end_spike.py`, `render_numbers.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** Predict and detect the behaviour a plan rewards, compared with what the company hopes for, and propose mitigations.

**Method.**
1. Encode the plan into `plan_params.json` (rates, tiers, thresholds, caps, period, SPIFFs, clawbacks) and confirm it with the user.
2. **Payout simulation** with `payout_simulator.py`: last year's closed deals (or synthetic distributions) → payout per rep, cost of sales %, and the marginal payout per extra $ near each threshold.
3. **Timing-gaming test** with `period_end_spike.py`: the share of bookings in the final 2 weeks of each period vs the expected share under uniform timing, and pull-in/push-out patterns around thresholds (close dates moving across period boundaries in snapshots).
4. **Discount-timing test:** the mean discount by week of period (shared with sales-intelligence-discount-leakage-analysis).
5. **Behaviour map (Kerr table):** for each plan feature, the behaviour rewarded, the behaviour hoped for, the evidence, and the counter-measure (e.g. annual true-up, smoothing, clawback, discount-adjusted credit).
6. **Recommendations:** each with expected direction of effect, evidence grade, and a **pilot or holdout design** where feasible.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| People do what is rewarded, not what is hoped for | Kerr (1975) | C·O |
| Non-linear (accelerating) commissions led enterprise-software reps to game deal timing and give price concessions | Larkin (2014) | B·S |
| Fiscal-year-end incentive contracts produce sales spikes and timing manipulation | Oyer (1998) | B·O |
| Quotas, bonuses and overachievement commissions affect effort; the structure matters | Chung, Steenburgh & Sudhir (2014) | B·S |
| Lump-sum bonuses can raise effort rather than only shift timing | Steenburgh (2008) | B·S |
| Goal thresholds increase unethical behaviour near the threshold | Schweitzer et al. (2004); Ordóñez et al. (2009) | B·L; C·O |
| Payout arithmetic | Identity | M |

**Minimum input.** The plan document or its parameters, plus ≥ 1 year of closed deals with rep, amount and closed_date. **Better:** snapshots (to see close-date moves), discounts, quotas per rep.

**Output.**
1. Decision summary.
2. Payout simulation table and curve (via sales-intelligence-executive-sales-brief).
3. Gaming-risk table with local tests (spike ratio, CI).
4. Kerr behaviour map.
5. Recommendations with grades and pilot design.
6. Action contract.

**Scripts.** `payout_simulator.py`, `period_end_spike.py`, `discount_by_period_week.py`, `wilson`. Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Not legal, tax or payroll advice.
- Never computes official payouts.
- Anonymises reps in outputs by default.
- Labels any predicted behavioural effect with its grade.
- A spike at period end is described as *consistent with* gaming, not proof (customers' fiscal cycles produce spikes too).

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
