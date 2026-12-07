---
name: sales-intelligence-market-scenario-planning
description: "Builds decision-anchored scenarios for an external shock or uncertainty affecting sales (competitor price cut, new entrant, regulation, macro downturn, channel shift), evaluates options across scenarios with preference for flexible options, and sets up early-warning signposts with pre-agreed If-Then triggers. Use for \"our biggest competitor just cut prices 20% - what do we do with Q3 targets?\", \"plan for a recession\", \"what if the regulation passes?\", \"build scenarios for next year's sales plan\", \"what early-warning signals should we watch?\". Not a single-number forecast (use sales-intelligence-forecast-call)."
---
# SalesIntelligence — Market scenario planning

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`. Not yet implemented: `number_trace.py`, `render_numbers.py`, `scenario_payoff.py`, `signpost_register_lint.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** Prepare a specific sales decision for plausible futures, and set up the signpost watch that tells you which future is arriving (combining scenario building with decision-anchored weak-signal monitoring).

**Method (adapted Intuitive Logics).**
1. **Anchor:** the decision (e.g. Q3 targets and pricing response), its owner, horizon and deadline.
2. **Driving forces:** list them with the user, and mark each as *fact (with source)* or *assumption*. The model does not invent competitor facts.
3. **Critical uncertainties:** rate each force on impact on the decision and uncertainty (a user-confirmed ordinal scale). Pick the 2 most impactful and uncertain to form 4 scenarios (or 3 if one axis is asymmetric).
4. **Scenario narratives:** each states the logic, its signposts, and what it implies for the decision.
5. **Options × scenarios payoff table** with `scenario_payoff.py`. The user supplies or confirms the payoffs, which are their numbers, not the model's. The script reports the payoff range, regret per option and the minimax-regret option. **Flexible or staged options are listed explicitly** (e.g. a temporary price match on renewals only, with a 60-day review).
6. **Signposts (vigilance):** for each scenario, 2–4 observable indicators with data source, threshold, owner and review cadence, including peripheral sources (lost-deal notes mentioning the competitor, partner feedback).
7. **Triggers:** If (signpost crosses its threshold) → Then (pre-agreed move) → Owner → By.
8. **Difference from sensitivity analysis:** the output states explicitly that ±10% sensitivity is not a scenario.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Evaluating a decision through scenarios changed experts' judgements in the direction of how options fared in the scenario; aggregate confidence did not change; experts came to prefer more flexible options | Phadnis, Caplice, Sheffi & Singh (2015) | B·O |
| Intuitive Logics process for firm-specific scenarios | Phadnis et al. (2014); Schoemaker (1995) | C·O; D·O |
| Visibility is not enough: vigilance (leadership commitment, foresight capability, flexible planning, coordination) | Phadnis & Schoemaker (2022) | D·O (method disclosure unconfirmed) |
| Weak signals and peripheral vision | Ansoff (1975); Day & Schoemaker (2006) | C·O; D·O (book) |
| Making scenario planning stick | Schoemaker & Phadnis (2025), MIT SMR | D·O |
| Minimax regret | Savage (1951) | M |
| Scenarios are not probability-weighted by default (scenarios ≠ forecasts) | Intuitive Logics practice | C/X |

**Minimum input.** The decision, the external development, and the user's options. **Better:** their own payoff estimates and the data sources available for signposts.

**Output.**
1. Decision anchor.
2. Forces table (fact or assumption).
3. 2×2 scenario frame with narratives.
4. Options × scenarios payoff and regret table.
5. Signpost register.
6. Trigger table (the action contract).
7. Caveat that scenarios do not reduce overconfidence by themselves.

**Scripts.** `scenario_payoff.py`, `signpost_register_lint.py` (each signpost has source, threshold, owner, cadence). Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- No invented market facts.
- No probabilities on scenarios unless the user insists, and then labelled subjective.
- Does not produce a forecast number (hand-off to sales-intelligence-forecast-call for "what if" numeric re-runs with adjusted rates).
- Claims about Phadnis's findings stay at the stated strength, with the transport-infrastructure domain noted.

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
