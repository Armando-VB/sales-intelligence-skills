---
name: sales-intelligence-rep-coaching-plan
description: "Diagnoses a rep's or team's performance gap from funnel data (pipeline creation, stage conversion, deal size, cycle time) against comparable peers, separates real gaps from noise and regression to the mean, and builds a coaching plan focused on evidence-backed drivers of sales performance with specific goals, task-focused feedback, progress checks and If-Then plans. Use for \"why is this rep behind quota?\", \"build a coaching plan for Maria\", \"where is my team losing deals in the funnel?\", \"prep my 1:1 with an underperforming AE\", \"which reps need coaching most?\". Not for HR performance decisions."
---
# SalesIntelligence — Rep coaching plan

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`. Not yet implemented: `number_trace.py`, `render_numbers.py`, `rep_funnel.py`, `rtm_check.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** Development coaching grounded in where the gap actually is and what is coachable.

**Method.**
1. **Peer set:** the same segment, role and tenure band (X). Declare n.
2. **Funnel decomposition** with `rep_funnel.py`. Bookings = pipeline created × stage conversions × average deal size, with cycle time alongside. Each component is compared with the peer median, with CIs (Wilson for rates, bootstrap for sizes and cycle times).
3. **Noise check** with `rtm_check.py`: does the gap persist across ≥ 3 periods (X)? Is the rep's latest period an extreme relative to their own history (regression to the mean)? Are the components distinguishable from peers given n, after the Benjamini–Hochberg correction over the rep's components (`references/shared/guardrails.md`)?
4. **Locate the bottleneck:** the component with the largest bookings impact (counterfactual: replace with the peer median, then recompute) that is statistically distinguishable.
5. **Driver hypotheses, not prescriptions.** The determinants most strongly *associated* with salesperson performance in meta-analysis (selling-related knowledge, adaptiveness, role ambiguity, work engagement) are used as a **checklist of hypotheses** for the bottleneck. That evidence is correlational, so under `references/shared/evidence-ladder.md` it supports "consider, as a hypothesis to test", never "coach X because it raises performance". Each hypothesis is confirmed or rejected by direct observation (call or deal review against the stage's exit criteria, a role-clarity check in the 1:1) before it shapes the plan, and the output labels it *hypothesis*, *observed* or *rejected*. Cognitive aptitude, although in the same meta-analysis, is **excluded from the checklist by repository convention** (X; privacy and HR-misuse guardrail, `references/shared/guardrails.md`): managers are not to assess it. No claim is made about whether it can change.
6. **Coaching plan.** The *methods* of the plan rest on experimental evidence (prescriptive claims allowed by `references/shared/evidence-ladder.md`); *what* is coached rests on the step-5 hypotheses:
   - 1–2 specific goals;
   - task-focused feedback (about the work, not the person);
   - practice;
   - weekly progress recorded;
   - If-Then plans for the rep (e.g. "If a prospect raises budget in discovery, then I ask the three budget-process questions before proposing a demo");
   - a review date.
7. **Team mode:** a matrix of reps × components showing which reps have distinguishable gaps, to prioritise manager time. Each cell is tested against the peer median, and all m = reps × components tests go through the Benjamini–Hochberg step (q = 0.10, X). Only passing cells are *distinguishable*. The output prints m and says that, uncorrected, 20 reps × 4 components at the 5% level would show about 4 chance gaps (80 × 0.05).

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| *Descriptive:* performance is consistently associated with selling-related knowledge (β ≈ .28), adaptiveness (.27), role ambiguity (−.25), cognitive aptitude (.23) and work engagement (.23). *Prescriptive use:* "consider, as a hypothesis to test" only (correlational studies) | Verbeke, Dietz & Verwaal (2011) meta-analysis of correlational studies | A·S descriptive; prescriptive capped at consider-and-test |
| Historical context only: the earlier determinant meta-analysis whose literature Verbeke et al. update. Its studies overlap, so it is **not** counted as independent support (`overlaps_with: verbeke2011`) | Churchill, Ford, Hartley & Walker (1985) | A·S (context; no added weight) |
| Exclude cognitive aptitude from manager assessment | Repository convention (privacy, HR misuse) | X |
| Feedback interventions help on average but over one-third of effects were negative; feedback that draws attention to the self rather than the task tends to hurt | Kluger & DeNisi (1996) | A·O |
| Specific goals; If-Then plans; progress monitoring (methods of the plan; meta-analyses of experimental studies, so prescriptive wording is allowed at the grade × domain level: "should" outside domain S) | Mento, Steel & Karren (1987); Gollwitzer & Sheeran (2006); Harkin et al. (2016) | A·O; A·L; A·L |
| Regression to the mean | Barnett et al. (2005) | M |
| Many reps × components compared: control the false discovery rate | Benjamini & Hochberg (1995) | M |
| Peer-band, ≥ 3 periods | Convention | X |

**Minimum input.** Per-rep opportunity history (created, stages reached, won/lost, amount, dates) for ≥ 3 periods, plus a peer set. **Better:** activity data, call notes, manager observations.

**Output.**
1. Funnel comparison table with CIs.
2. Noise check verdict.
3. Bottleneck and counterfactual impact.
4. Driver hypothesis.
5. Coaching plan (goals, feedback focus, practice, If-Then, progress check).
6. Action contract.

**Scripts.** `rep_funnel.py`, `rtm_check.py`, `wilson` and `bootstrap_ci` (sicore). Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Not for termination, PIP or compensation decisions; it declines and explains.
- No personality or IQ assessment.
- Compares only within the declared peer set.
- One bad quarter is never a diagnosis on its own.

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
