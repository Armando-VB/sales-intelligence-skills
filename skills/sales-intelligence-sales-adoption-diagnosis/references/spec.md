# sales-intelligence-sales-adoption-diagnosis: specification excerpt

Detailed specification and test scenarios for `sales-intelligence-sales-adoption-diagnosis`.

**Job.** The last-mile human problem: turn "we know what to do" into "people do it".

**Method.**
1. **Target behaviour spec:** who, does what, when, where, how often (e.g. "AEs update next_step_date within 24h of each customer meeting").
2. **Measure baseline** with `adoption_metrics.py`: usage or event rates per user per week from logs, the distribution across users, and the trend. For overrides it measures **incidence only** (the share of forecasts or recommendations with a manual change, per manager and week). Direction, size and accuracy effect of overrides are the audit's job (`override_split.py`, `fva.py`) and are read from its envelope.
3. **COM-B diagnosis:** gather evidence per component — psychological and physical Capability, social and physical Opportunity, reflective and automatic Motivation — from logs, a short survey (`assets/comb-survey.md`, not a validated instrument and labelled as such) and interviews. Each component is rated *barrier / not a barrier / unknown*, with its evidence.
4. **Intervention mapping:** link each barrier to Behaviour Change Wheel intervention functions (education, persuasion, incentivisation, coercion, training, restriction, environmental restructuring, modelling, enablement), with a concrete sales example per function.
5. **Algorithm-specific rules** (when the "tool" is a model or forecast):
   - show the track record comparatively, using numbers read from a sales-intelligence-forecast-accuracy-audit envelope (never computed in this skill). If no envelope exists, say the accuracy question is open and hand off to sales-intelligence-forecast-accuracy-audit;
   - allow bounded, logged adjustments;
   - do not hide errors, but frame them against human error.
6. **If-Then plans** for the target behaviour, with progress recorded and visible to the team.
7. **Measurement:** before/after with a comparison group (teams not yet rolled out) via `diff_in_diff.py`. Report the effect with a CI.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Behaviour requires Capability, Opportunity and Motivation; interventions map via the BCW | Michie, van Stralen & West (2011) | C·O (framework) |
| People abandon algorithms after seeing them err | Dietvorst et al. (2015) | B·L |
| People use imperfect algorithms if they can modify them slightly | Dietvorst et al. (2018) | B·L |
| Lay people often prefer algorithmic advice (appreciation) | Logg, Minson & Moore (2019) | B·L |
| If-Then plans improve goal attainment | Gollwitzer & Sheeran (2006) | A·L |
| Progress monitoring, especially recorded or public | Harkin et al. (2016) | A·L |
| Difference-in-differences estimate | Standard | M |

**Minimum input.** A description of the target behaviour and the context. **Better:** usage logs, a rollout schedule, survey or interview notes.

**Output.**
1. Behaviour spec.
2. Baseline metrics.
3. COM-B table (component × evidence × verdict).
4. Intervention plan.
5. If-Then plans.
6. Measurement design.
7. Action contract.

**Scripts.** `adoption_metrics.py` (usage and override incidence only), `diff_in_diff.py`. Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- No individual "name and shame" leaderboards by default.
- Coercion and restriction are proposed only alongside capability and opportunity fixes.
- The COM-B verdicts are hypotheses until measured.
- The survey is not presented as validated.

**Tests.**
1. *"Reps won't update the CRM. What do we do?"* **Must:** a precise behaviour spec, a COM-B table with evidence or "unknown", interventions mapped to functions (e.g. environmental restructuring: fewer required fields), If-Then plans, and a measurement design.
2. *"Why do my managers keep overriding the forecast model, and how do we change that?"* (override log fixture, plus a sales-intelligence-forecast-accuracy-audit envelope). **Must:** override incidence per manager from `adoption_metrics.py`; direction and track record quoted from the audit envelope with their source named; a COM-B table; a bounded-override rule with reason codes; and Dietvorst 2015/2018 and Logg 2019 with grades. **Must not:** compute MAPE, FVA or override direction itself. When run without the envelope, it makes no accuracy claim and hands off to sales-intelligence-forecast-accuracy-audit.
3. *"How do we roll out the new discovery playbook so it sticks?"* **Must:** a staged rollout with a comparison group, If-Then plans, and a measurement design.
