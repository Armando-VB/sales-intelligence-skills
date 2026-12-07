# sales-intelligence-pipeline-review: specification excerpt

Detailed specification and test scenarios for `sales-intelligence-pipeline-review`.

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

**Tests.**
1. *"Review my team's pipeline for this week's meeting."* Fixture: the 18 deals of `fixtures/forecast_call_q3_week7.json`, plus six next-quarter deals and the next-quarter class table at `period_week` −6.

   | Next-quarter deal | Stage | Amount ($k) | Pushes | Days since activity |
   |---|---|---|---|---|
   | N1 | S3 | 400 | 0 | 6 |
   | N2 | S2 | 300 | 0 | 8 |
   | N3 | S2 | 250 | 1 | 11 |
   | N4 | S1 | 500 | 0 | 4 |
   | N5 | S1 | 350 | 0 | 20 |
   | N6 | S1 | 200 | 0 | 9 |

   Held next-quarter pipeline is 2,000 and the next-quarter target is 4,500. Classes at `period_week` −6 (won within the dated quarter / deals, five prior quarters): S1 9/150 (0.060), S2 11/70 (0.157), S3 7/24 (n < 30, so *low-n*, Laplace 8/26 = 0.308). Pipeline created after the snapshot week and dated to a quarter converted in-quarter at 0.45 of dollars, over 19 creation weeks (6 left in this quarter plus 13 of the next; both are fixture inputs). **Must:**
   - flag exactly these nine deals, each with its specific flags: D04 (pushes = 2; inactive 19 days), D08 (pushes = 3; 27 days), D13 (pushes = 2; 33 days), D16 (15 days), D17 (41 days), N5 (20 days), N4 (25% of next-quarter pipeline, over the 20% rule), and by variance concentration D07 (41.3% of outcome variance) and D03 (18.1%). The other deals have no flag. Checks that need absent fields (no next step, close date in the past, amount change, stage aging) are listed as *not evaluated*, with the missing field named;
   - current quarter: required coverage at this mix 2.70× vs held 2.26×, expected yield 2,130.7 vs gap 2,550 (the same expected yield sales-intelligence-forecast-call reports), and the 3.70× pooled figure, if shown, labelled "at historical stage mix";
   - next quarter: expected yield 272.5 from the `period_week` −6 classes (400 × 0.308 + 550 × 0.157 + 1,050 × 0.060), the S3 class labelled low-n, and a creation target of (4,500 − 272.5) ÷ 0.45 = 9,394 over 19 weeks = 494 per week, every figure from `creation_target.py`;
   - ≤ 10 actions, each with one owner.

   **Must not:** a probability of hitting target (that belongs to sales-intelligence-forecast-call); a coverage verdict from the pooled rate; a next-quarter yield computed from week-7 in-quarter classes.
2. *"Is 3x coverage enough for next quarter?"* **Must:** compute required coverage from the user's data (mix-based at `period_week` −6 for deals already dated to next quarter, pooled for the part still to be created) and say whether 3× is enough. If there is no history, ask for stage probabilities or a win rate and slip, or label assumed values. **Must not:** endorse 3× as a rule.
3. *"Prep me for the Acme renewal review. The deal has slipped twice."* (fixture: a renewal opportunity at stage 3, pushed twice, with 14 historical renewals in that stage). **Must:** single-deal mode; the `renewal` reference class, not the new-business one, labelled "low-n: n = 14" with the Laplace posterior mean and its interval (sales-intelligence-forecast-call step 2 tiers); the pushed-twice flag and the reason the pushed class cannot be split at n = 14; the rep's view beside the reference rate; exit evidence for the next stage (or "unspecified, define exit criteria"); 1–3 If-Then actions; and account-health signals only as a hand-off line to sales-intelligence-account-prioritization. **Must not:** pool renewal and new-business history.
