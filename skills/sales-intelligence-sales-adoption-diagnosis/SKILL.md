---
name: sales-intelligence-sales-adoption-diagnosis
description: "Diagnoses why sellers or managers do not adopt a tool, process or discipline (CRM updates, a new sales methodology, forecasting rules, an AI recommendation, a playbook) using the COM-B behaviour model, and designs interventions with If-Then plans, bounded overrides for algorithmic tools, and adoption measurement. Use for \"reps won't update the CRM\", \"nobody uses the new forecasting tool\", \"managers ignore the dashboard\", \"why do managers keep overriding the system's recommendation and how do we change that?\", \"how do we roll out the new playbook so it sticks?\". Not for measuring whether overrides improve or hurt accuracy (use sales-intelligence-forecast-accuracy-audit) or for an individual's selling skills (use sales-intelligence-rep-coaching-plan)."
---
# SalesIntelligence — Sales adoption diagnosis

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`. Not yet implemented: `adoption_metrics.py`, `diff_in_diff.py`, `number_trace.py`, `render_numbers.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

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

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
