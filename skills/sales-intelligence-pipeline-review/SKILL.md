---
name: sales-intelligence-pipeline-review
description: "Inspects open sales pipeline for a team, a rep or a single deal: coverage against the coverage actually required, stalled and aging deals, pushed close dates, missing next steps, deal concentration and how much new pipeline must be created. Use for weekly pipeline reviews, inspections of a named open deal (new business, renewal or expansion: its stage, close date and slips) and requests like \"review my pipeline\", \"which deals are stuck?\", \"do we have enough pipeline for next quarter?\", \"is 3x coverage enough?\", \"help me prep for my deal review on Acme\", \"the Acme deal's close date keeps moving, what do I say in the review?\", \"what should my team chase this week?\". Returns a prioritized deal action list. Not for the period number you submit (use sales-intelligence-forecast-call), past forecast accuracy (use sales-intelligence-forecast-accuracy-audit) or account health and churn risk (use sales-intelligence-account-prioritization)."
---
# SalesIntelligence — Pipeline review

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`, `coverage.py`, `reference_class.py`. Not yet implemented: `creation_target.py`, `number_trace.py`, `pipeline_flags.py`, `render_numbers.py`, `stage_aging.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** The weekly inspection: which deals need action, and whether there is enough pipeline for this and the next two periods. A single-deal mode prepares one deal review.

**Method.**
1. Validate the input and set the periods in scope: current, next and next+1.
2. **Required coverage** per period with `coverage.py`, computed on **this pipeline's own composition**:
   - **Expected yield** = Σ over open deals dated to the period of amount × the deal's in-period probability, from `reference_class.py` at the same `period_week` (stage × push partition, per `opp_type`, sufficiency tiers and size handling exactly as in sales-intelligence-forecast-call (see `references/spec.md`)). This is the same number sales-intelligence-forecast-call reports as open-deal EV, so the two skills cannot disagree on the same data.
   - **Required coverage** = pipeline held ÷ expected yield; **pipeline needed at this mix** = gap ÷ (expected yield ÷ pipeline held). The verdict is *short* when expected yield < gap. A late-stage pipeline therefore needs less coverage than an early-stage one, as it should.
   - **Next and next+1 periods**. A deal dated to a future period is classified at its own `period_week` (−6 for next quarter when today is week 7 of 13, −19 for next+1), and the history is the snapshots whose deals were dated to a period and sat at that same `period_week`, won within the period they were dated to. Each past period supplies one snapshot week, so six quarters of snapshots give 5 observed periods for a −6 cell and 4 for a −19 cell. Sufficiency tiers apply per cell, and n counts deals, not periods. A far period needs snapshots covering at least k + 4 periods for k periods ahead (X). With less, the period is run in pooled mode with user-supplied rates, labelled so.
   - **Pooled-rate coverage** `1 / (win_rate × (1 − slip))` (dollar-weighted eventual win rate and slip of pipeline dated to the period at the same week, from snapshots) is used only for **pipeline not yet created** (step 6) and for periods with no open deals yet. Wherever it is printed next to a mix-based figure, it is labelled "at historical stage mix" and is never the verdict.
   - The output gives raw coverage, required coverage at this mix, pipeline needed vs held, and expected yield vs gap. With summary tables only, the size-advantage sensitivity is printed beside the reference-class figure.
   - Degraded mode (no snapshots): the user supplies stage probabilities (or a win rate and slip for pooled mode), and the output is labelled *user-supplied*.
   - **The skill never defaults to 3×.**
3. **Aging** with `stage_aging.py`: days in current stage vs the distribution of *won* deals' time in that stage (history). Flag deals above the P80 (X).
4. **Flags** with `pipeline_flags.py`:
   - push_count ≥ 2;
   - no activity in > 14 days (X);
   - no next step in S3+;
   - close date in the past;
   - amount changed > 50% (X);
   - single deal > 20% of period pipeline (X);
   - **variance concentration:** the deal's share of outcome variance, a²·p·(1−p) ÷ the sum over the period's open deals, is ≥ 15% (X). This is the quantity sales-intelligence-forecast-call step 8 ranks by, so the deals that move this period's number are always inspected here too.
5. **Reference-class probability** per deal with `reference_class.py` (stage × push class, back-off when n < 30, X). This gives each deal an outside-view number next to the rep's view.
6. **Creation target** with `creation_target.py`: pipeline that must be created per remaining week to reach required coverage for next period, using historical in-period conversion of *newly created* pipeline (if history exists).
7. **Prioritise:** rank deals by expected value at stake (amount × reference probability) among flagged deals. Show ≤ 10 deal actions (X).
8. **Single-deal mode:**
   - reference class for the deal (stage, size band, age, pushes) with n and CI;
   - the rep's stated probability or category next to it;
   - the 3 pieces of evidence that would move the deal to the next stage (from the user's stage exit criteria if provided; otherwise "unspecified, define exit criteria");
   - deal actions.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Required coverage is arithmetic on your own pipeline's expected yield (stage mix included), not 3–4× | Mathematical identity | M (the 3–4× heuristic is D and is not used) |
| Judge each deal first by its reference class (outside view), then adjust (a method default, with these sources as support, not proof) | Kahneman & Lovallo (1993); Flyvbjerg (2006) | C·O; C·O |
| Judgemental forecasts are prone to optimism and need structured correction | Lawrence et al. (2006), narrative review | C·O |
| Rates include lost and disqualified deals | Survivorship | M |
| Staleness and aging thresholds | Convention | X |
| Do not turn activity counts into causal advice | `references/shared/guardrails.md` | M/C |

**Minimum input.** Open opportunities with id, owner, stage, amount, close_date, and `stage_entered_date` or snapshots. **Better:** 4+ periods of snapshots, `last_activity_date`, `next_step_date`.

**Output.** Coverage table (period × held × required × gap); flagged-deal table (deal, flags, ref-class p with CI, EV); weekly creation target; ≤ 10 deal actions; action contract. Single-deal mode: a one-page deal review.

**Scripts.** `coverage.py`, `stage_aging.py`, `pipeline_flags.py`, `reference_class.py`, `creation_target.py`. Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Refuses to state a coverage target without conversion data. It asks, or labels the target as user-supplied.
- Does not produce the period forecast; it hands off to sales-intelligence-forecast-call.
- Does not recommend "more activity" as a cause of wins without a test.
- Single-deal probabilities are shown to whole percentage points with their CI.

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
