---
name: sales-intelligence-quota-capacity-planning
description: "Plans sales capacity and quotas: whether the sales team can deliver the target, how many reps to hire and when given ramp and attrition, and how to split a target into territory and rep quotas that are achievable and fair. Use for annual or quarterly planning requests such as \"set quotas for next year\", \"is a $40M target realistic with this team?\", \"how many AEs do we need to hire?\", \"our quotas feel unfair across territories\", \"what attainment should we expect?\", \"how much over-assignment should we build in?\". Not for designing commission rates, accelerators or SPIFFs (use sales-intelligence-incentive-plan-review)."
---
# SalesIntelligence — Quota capacity planning

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`. Not yet implemented: `attainment_check.py`, `attainment_shift.py`, `capacity_model.py`, `hiring_plan.py`, `number_trace.py`, `over_assignment.py`, `quota_allocation.py`, `render_numbers.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** Connect the company target to deliverable capacity, then allocate quotas.

**Method.**
1. **Capacity** with `capacity_model.py`. For each rep, expected bookings in month t = ramped productivity × ramp(tenure in months) × survival(t). Ramped productivity is the median bookings per fully ramped rep in the segment (history). `ramp(·)` is the median attainment of past hires by tenure month divided by ramped productivity (history), or a user-supplied curve. `survival(·)` is one minus the historical attrition hazard. Output expected capacity and its P10–P90 from a seeded bootstrap of rep-quarter productivity and Bernoulli attrition draws, and the gap to target at P50.
2. **Hiring plan** with `hiring_plan.py`. Expected capacity is linear in the number of hires, so the solve is exact, not a search. For a hire starting in month m, the in-year yield per hire is `Σ_{t=m..12} ramped productivity × ramp(t−m) × survival(t−m)`. The plan is `k = ceil(gap_at_P50 / yield(m))` for the user's earliest feasible start month m (recruiting lead time, X default 2 months), capped by a user-supplied maximum. The script then re-simulates with those hires and reports P(capacity ≥ target). It also reports the largest share of the gap that hiring can close *this* year and the month from which the plan closes the gap fully.
3. **Allocation** with `quota_allocation.py`: split the target by a declared blend of (a) territory potential (an account count or potential proxy the user provides) and (b) historical performance. The blend weights are X, defaulting to 50/50, and are shown. The skill warns that pure history-based allocation can produce ratchet effects.
4. **Attainment realism** with `attainment_check.py`: compare each rep's implied quota with the historical attainment distribution (share of reps ≥ 100%, median attainment). Flag quotas that put a rep above the P90 of historical attainment (X).
5. **Over-assignment** with `over_assignment.py`. Definition: the over-assignment ratio is Σ quotas ÷ company target. For each ratio on a grid (100% to 130% in 5-point steps, X), the script draws each rep's attainment from the empirical attainment distribution (seeded bootstrap), and reports expected company bookings and **P(company bookings ≥ target)**. Assumption, printed with the result: attainment is independent of the quota level (mechanical model, see step 6). The output is a table of ratio against probability. The user chooses the ratio, and no "standard" percentage is given.
6. **Attainment shift** with `attainment_shift.py`, for "what happens if we raise quotas by g". Two models, always labelled:
   - **Mechanical (zero response):** bookings stay the same, so attainment_i' = attainment_i ÷ (1 + g). This is arithmetic, and it is shown as a lower bound on what raising quotas does to attainment, not as a prediction.
   - **Response elasticity ε:** bookings' = bookings × (1 + g)^ε. If history has ≥ 2 periods with different quotas per rep, the script estimates ε from a within-rep regression of log bookings on log quota, with a CI, and flags that quota changes are usually set from expected potential, so the estimate is associational. Otherwise it prints a sensitivity table for ε ∈ {0, 0.25, 0.5} (X), labelled "assumptions, not estimates".
   - The skill states that goal-setting research suggests effort responds to harder specific goals, so ε = 0 is a floor, and that no evidence in the repository sizes ε for this team.
7. **Ethics check:** list where quotas are set so that many reps will be *just short* near period end (a known risk zone for unethical behaviour) and route to sales-intelligence-incentive-plan-review if the plan has steep thresholds.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Specific, challenging goals raise performance relative to "do your best" | Mento, Steel & Karren (1987) meta-analysis; Locke & Latham (2002) narrative synthesis; Latham & Baldes (1975) field study | A·O; C·O; B·O |
| Goals can cause unethical behaviour, especially when people are just short of the goal | Ordóñez et al. (2009); Schweitzer, Ordóñez & Douma (2004) | C·O; B·L |
| Quota, bonus and overachievement-commission structures change sales effort | Chung, Steenburgh & Sudhir (2014) | B·S |
| Setting this year's targets from last year's output invites withheld effort (ratchet) | Weitzman (1980) | C·O (theory) |
| Practitioners commonly regard territory misalignment as a material productivity cost. The skill measures it on the user's own data (quota-vs-potential dispersion) and does not rest any rule on this claim | Zoltners & Lorimer (2000), practitioner-oriented journal, method disclosure unconfirmed | D·S |
| Capacity, ramp and attrition arithmetic | Identity | M |
| Blend weights, P90 flag | Convention | X |

**Minimum input.** Target; rep roster (start date, role, segment); productivity history per ramped rep (≥ 4 quarters, X); ramp assumption (history or user). **Better:** attrition history, territory potential proxy, historical attainment per rep.

**Output.**
1. Capacity vs target (P10/P50/P90).
2. Hiring plan table.
3. Quota allocation table with method weights.
4. Attainment realism flags.
5. Over-assignment table (ratio × P(company ≥ target)) and the attainment-shift table.
6. Action contract.

**Scripts.** `capacity_model.py`, `hiring_plan.py`, `quota_allocation.py`, `attainment_check.py`, `over_assignment.py`, `attainment_shift.py`, `wilson` (via sicore). Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Never divides the target evenly by headcount without warning.
- Does not output individual quotas without stating the method and weights.
- Not an HR or legal tool.
- No "industry-standard attainment" claims (D at best, so not used as a rule).

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
