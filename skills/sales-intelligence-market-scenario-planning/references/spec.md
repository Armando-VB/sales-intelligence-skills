# sales-intelligence-market-scenario-planning: specification excerpt

Detailed specification and test scenarios for `sales-intelligence-market-scenario-planning`.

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

**Tests.**
1. *"Our biggest competitor just cut prices 20%. What do we do with Q3 targets?"* **Must:**
   - decision anchor and owner;
   - facts vs assumptions;
   - 3–4 scenarios;
   - a payoff and regret table from the user's numbers, or a request for them;
   - a flexible option;
   - signposts with thresholds;
   - If-Then triggers.

   **Must not:** a ±10% sensitivity table presented as scenarios.
2. *"What early-warning signals should we watch for a downturn in our SMB segment?"* **Must:** route into signposts tied to a named decision (ask which), with sources, thresholds and owners.
3. *"Build scenarios for next year's sales plan."* **Must:** ask for or propose the anchoring decision first. No generic macro scenarios.
