# sales-intelligence-forecast-call: specification excerpt

Detailed specification and test scenarios for `sales-intelligence-forecast-call`.

**Job.** Produce the period call: P10, P50 and P90, P(hit target), and a recommended call under the user's cost of error. Also stress-test the commit, and list the few deals that move the number. See `references/spec.md` for a full worked example.

**Method.**
1. Validate the input. Establish the period, the week of period, the target, and closed-to-date.
2. Build reference classes from snapshots at the **same week of period** with `reference_class.py`, separately per `opp_type` (never pooled). Classes are a **partition** (mutually exclusive, collectively exhaustive): split a stage into "pushed ≥ 2" and "pushed < 2" only when both cells have n ≥ 30 (X); otherwise use the stage whole. Every class gets two rates: **count-based** (Wilson CI) and **dollar-weighted** (deal-level bootstrap CI, 2,000 resamples, seed 42, when deal rows exist; none in summary-table mode).
   - **2a. Size handling with summary tables only** (`inputs.mode = "summary"`). Each deal's probability is its class's count-based rate (the **reference-class run**). The dollar-weighted rates give the **size-advantage sensitivity**: the class totals if this quarter's deals have the size spread that history had. The two runs are a **bracket**. When larger deals won more (dollar ÷ count ratio above 1, as in all seven classes here), the count-based run is expected to understate class dollars, and the dollar-weighted run is approximately right when this quarter's within-class size spread is no wider than history. When the ratio is below 1 the roles reverse. Both runs are always computed and both appear in the decision summary. No ratio threshold switches between them. The lower median is the **floor** and the recommended call (step 6). The higher median is the **ceiling**, and the skill never recommends a call above it. The reference-class run is the only one covered by the step 7 backtest, and that backtest usually cannot separate the two runs (see `references/spec.md` worked backtest). The output names the deals far above their class's typical size (amount > 3× the open-deal median of the class, X, or above the historical class P95 when it is supplied) as the ones the ceiling could still understate, and adds the action "supply deal-level rows or class moments" (see `assets/output-template.md`).
   - **2c. Class moments (`inputs.mode = "summary-moments"`).** If the class table also carries the historical `mean_amount` m and `sd_amount` s of each class's deals (two aggregate columns), `reference_class.py --size-moments` fits a linear size effect inside each class, p(a) = r + γ·(a − m), where r is the count-based rate. For a linear effect the dollar-weighted rate equals r + γ·s²/m, so γ = (dollar rate − r)·m / s² is identified from the table alone. Each deal's probability is p(amount), clamped to [0.02, 0.98] (X) and flagged when the amount lies beyond m ± 3s. This size-adjusted run becomes the single headline and replaces the bracket. The identity is M, and the linearity is a convention (X) that the output states.
   - **2b. Size model when deal-level history exists** (`inputs.mode = "snapshot"`). `reference_class.py --size-model` fits, per `opp_type`, a logistic regression of in-period win on class indicators plus **one common slope β** on z = log(amount ÷ class median amount), by maximum likelihood (Newton–Raphson, standard library). It reports β with a Wald 95% CI, a likelihood-ratio test against the class-only model, and per-class slopes for every class with n ≥ 30 as a diagnostic of the common-slope assumption (a convention, X). Each deal's probability is logistic(α_class + β·z). This **size-adjusted run** is the headline in snapshot mode. It needs no switch: when β is near 0 it reproduces the count-based class rates (with β fixed at 0 the class-only fit returns exactly those rates), and its parameter uncertainty enters `--param-uncertainty` by drawing (α, β) from the fitted asymptotic normal. A deal whose amount lies outside the class's historical P5–P95 amount range has z clamped to the nearest bound and is flagged "outside history". The dollar-weighted run is then shown only in `references/method.md` diagnostics, not in the summary. Low-n classes (below) are fitted with the class intercept fixed at the Laplace value and the common β; unscored classes stay unscored.
   - **Sufficiency tiers.** Apply them per `opp_type`, to the stage-whole cell when a split fails. No class is borrowed from another `opp_type`.

     | n in the cell used | Probability | Label | Consequence |
     |---|---|---|---|
     | ≥ 30 | empirical rate | calibrated | none |
     | 10–29 | Laplace posterior mean (k+1)/(n+2), where k of n were won (9 of 14 gives 0.625) | **low-n** | the interval is shown, and `--param-uncertainty` is forced for that `opp_type`'s headline range |
     | < 10 | none: the class's deals are **unscored** | **unscored** | excluded from EV and listed with their amount. The range is bracketed (all unscored deals lost, all won) and the user is asked for stage probabilities |

   - `--manual-probs FILE` overrides any tier. The probabilities are labelled *uncalibrated* and logged as overrides.
   - The period range convolves the deal outcomes of all `opp_type`s, so a low-n renewal class widens the total through its parameter uncertainty and is never hidden by pooling.
   - Degraded mode (no snapshots): use the user's stage probabilities, labelled uncalibrated, and recommend sales-intelligence-forecast-accuracy-audit after the period.
3. Compute the distribution with `forecast_range.py`: an exact convolution of independent deal outcomes (Monte Carlo if too large). The optional `--param-uncertainty` flag draws class rates from Beta(k+1, n−k+1). `--common-shock S` adds a shared quarter-wide shift of the logit of every deal's probability, drawn from N(0, S²), and is always reported as a sensitivity with S = 0.5 (X). `--what-if DEAL=STAGE` recomputes everything with one deal moved, so no "what would change" number is ever computed in prose. `--rate-weight {count,dollar,size-model,size-moments}` selects the run. `--size-moments` is the third summary-table option (step 2c). By default summary mode computes count and dollar (a bracket), summary-moments mode computes the moment model (headline), and snapshot mode computes the size model (headline). `--variance-scale k` rescales deviations from the EV by k (used by step 7). Output EV, SD, P10/P50/P90, P(≥ target), P(≥ each submitted call), concentration (top-3 share of EV) and each deal's share of variance.
4. **Commit stress test** with `commit_check.py`: the commit total, the model EV of committed deals (count-based class rates) and the historical commit realisation (dollar-weighted, if available), each reported under its own name. The gap between the commit total and these expectations is the part of the call that relies on non-committed deals.
5. **Calibration input:** if a sales-intelligence-forecast-accuracy-audit envelope exists, read past bias, interval coverage and FVA per level. Otherwise compute a minimal version with `fva.py` if past submissions are provided.
6. **Recommended call.**
   - **Bracket mode** (summary tables, no moments): the call is the **floor**, the lower of the two medians. The skill says why: neither run can be validated on the history supplied, and calling from the lower run is the conservative choice when the manager track record shows over-calling (step 5, if available). The **ceiling** is the higher median. The call moves up into the bracket only when the user supplies evidence that the size effect holds (deal rows or class moments), which replaces the bracket with one size-adjusted run.
   - **Single-run modes** (snapshot, summary-moments, user-supplied probabilities): the call is the P50.
   - If the user gives a cost ratio *co* (over-call) to *cu* (under-call), the call is the quantile *cu/(cu+co)* of the same run, and in bracket mode of both runs (the floor is the lower).
   - **Decision-robustness line.** For the user's stated decision (for example "commit $4.2M"), report P(≥ that call) under each run. Say *robust* if both are on the same side of 50% (X). Otherwise say *depends on the size assumption* and name the data that would settle it.
   - Any submitted call above the P50 is shown with its probability, under each run in bracket mode.
7. **Interval honesty (two-sided).** State the independence assumption and show the `--common-shock 0.5` range beside the independent one. Backtest the method on history: with snapshots, `forecast_range.py --backtest` rebuilds the classes from the *other* periods for each past period and records EV, SD, P10 and P90 at that week of period. With summary statistics only, `--calibration-table` takes the same four columns plus the actual. Then compute, for each past period, z = (actual − EV) / SD, and two screens at the 5% level (X):
   - **Coverage:** k of n actuals inside P10–P90, with a Wilson CI against the nominal 0.80.
   - **Dispersion:** T = Σz² compared with the 2.5% and 97.5% quantiles of χ² with n degrees of freedom (an approximation, because z is only approximately standard normal, so it is a screen and not a proof).
   - **Bias:** mean(actual − EV) with a t 95% interval on n − 1 degrees of freedom. If the interval excludes 0, the skill reports the bias-adjusted figures (EV shifted by the mean error) beside the unadjusted ones. Otherwise it reports the interval and says whether it contains the gap between the two runs' EVs. If it does (e.g., −0.47 to +0.52 against 0.26 in `fixtures/forecast_call_q3_week7.json`), the backtest cannot choose between them.
   - **Verdicts.** Too narrow (Wilson upper bound < 0.80, or T above the upper quantile): the headline range switches to the shared-shock range. Too wide (Wilson lower bound > 0.80, or T below the lower quantile): the headline range switches to the variance-rescaled range with k = √(T/n), and the original is shown beside it. Otherwise the headline is unchanged, and the output says "k of n inside, T = …, no calibration problem detected; n periods detect only gross miscalibration". The skill never widens or narrows by an unspecified amount.
   - With n = 6, the coverage screen can reject only 2 or fewer hits (too narrow). The dispersion screen has more power in both directions, which is why both are run. In the worked backtest (`references/spec.md`), the result is 6 of 6 inside (Wilson 0.61–1.00) and T = 2.70 inside 1.24–14.45: no rejection.
8. **Number-moving deals:** list the ≤ 5 deals with the largest EV or variance contribution, each with one If-Then action. Everything else is handed off to sales-intelligence-pipeline-review.
9. **Bind, render and self-check.** Write the output from `assets/output-template.md`, where every number is a placeholder from the headline paths (`references/spec.md`), run `render_numbers.py`, then `action_contract_check.py` and `number_trace.py` (`references/shared/guardrails.md`). Fix any failure with a script flag, for example `--what-if` for a "what would change" figure, never by typing a number.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Forecast as a distribution from base rates, not a single number from inside-view stories (a method default, supported by these sources, not proved by them) | Kahneman & Lovallo (1993); Flyvbjerg (2006); Tetlock & Gardner (2015) (book, D); Mellers et al. (2014) | C·O; C·O; D; B·L |
| Upward judgemental adjustments tend to reduce accuracy; large, informed adjustments can help | Fildes et al. (2009) | B·O |
| Allow small, logged, reason-coded overrides rather than forbidding human input | Dietvorst, Simmons & Massey (2018) | B·L |
| Optimal point under asymmetric linear loss is the critical-fractile quantile | Granger (1969) | M |
| Exact sum-of-Bernoulli distribution; Beta posterior for rate uncertainty | Standard probability | M |
| A deal's probability is a per-deal estimate (count-based class rate, or size-adjusted logistic model with class intercepts and a common size slope); a dollar-weighted class rate is used only for the labelled size-advantage sensitivity | Definition of a reference-class frequency; logistic regression by maximum likelihood | M (common slope and clamping: X) |
| Floor and ceiling: the two runs bracket an unmeasured size effect, and the call comes from the lower median until deal rows or moments exist | Method default (no source claims it is optimal) | X |
| With a linear size effect inside a class, the dollar-weighted rate equals r + γ·s²/m, so the slope γ is identified from class moments | Identity (covariance of amount and probability) | M (linearity: X) |
| Low-n class probability is the Laplace posterior mean (k+1)/(n+2), the posterior mean of a uniform Beta(1, 1) prior (the same prior family as the Beta posteriors above) | Standard Bayesian estimator | M |
| Two-sided interval screens: Wilson coverage against 0.80 and T = Σz² against χ² quantiles | Wilson (1927); χ² distribution of a sum of squared standard normals (approximate here) | M |
| Back-off n ≥ 30; n ≥ 10 for low-n; top-5 deals; staleness | Convention | X |

**Minimum input.**
- *Deal mode:* open opportunities (id, stage, amount, close_date, forecast_category), closed-to-date, target, week of period.
- *Calibrated mode* adds `opportunity_snapshots` for ≥ 4 complete periods (X).
- *Size-adjusted mode* adds deal-level snapshot rows (amount per historical deal at the same week of period).

**Output.**
1. Decision summary.
2. Range table (P10/P50/P90, P(≥ target), P(≥ each submitted call)).
3. Commit stress table.
4. Concentration.
5. Recommended call and its rationale.
6. Number-moving deals.
7. Action contract.
8. Optional fan chart via sales-intelligence-executive-sales-brief.

**Scripts.** `reference_class.py` (with `--size-check`, `--size-model` and `--size-moments`), `forecast_range.py`, `commit_check.py`, `fva.py`, `coverage.py` (mix-based coverage, so the coverage note matches sales-intelligence-pipeline-review). Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Never outputs a single number without a range.
- Never treats "Commit" as probability 1.
- Never nests classes: a deal gets exactly one reference class, and the complement of a split is computed (mutually exclusive, collectively exhaustive).
- Never pools `opp_type` values, and never presents a dollar-weighted class rate as a deal's probability.
- In bracket mode, never headlines one run alone: both appear in the decision summary. Never recommends a call above the ceiling, and never calls the floor "evidence-based" without naming the bracket.
- Never gives a probability for an unscored class (n < 10). It brackets the amount and asks for stage probabilities.
- Never describes a detected bias as "slight" or "may be": it reports the bias-adjusted figure beside the unadjusted one.
- Refuses to state "calibrated" without history.
- Warns when the top 3 deals hold > 40% of EV (X).
- Does not adjust probabilities on the basis of narrative ("the champion loves us") unless the user supplies a reason code. It then logs that as an override.
- Hands time-series (no-deal) forecasting requests to sales-intelligence-run-rate-sales-forecast.
- Never presents a free-typed number: every figure is bound and traced at the final step (`references/shared/guardrails.md`).

**Tests.**
1. The canonical Q3 week-7 prompt (fixture `fixtures/forecast_call_q3_week7.json`, summary mode). **Must** verify each value against script JSON outputs:
   - the bracket: reference-class run P(≥ 4,200) = 27.5% and P10/P50/P90 2,920 / 3,750 / 4,690; size-advantage sensitivity 40.5% and P10/P50/P90 3,180 / 4,010 / 4,920; both in the decision summary, with the reason the data cannot choose (backtest bias interval −0.47 to +0.52 contains the 0.26 gap);
   - the recommended call is the floor, 3,750 (3,460 under a 2:1 cost ratio; 3,720 at the ceiling), the ceiling 4,010, and no call above it;
   - the decision-robustness line: P(≥ 4,200) is below 50% under both runs, so the decision not to commit $4.2M is robust;
   - commit EV 1,173.6 (reference class), 1,304.7 (sensitivity) and 1,255.8 (historical realisation) vs 1,820 committed;
   - top-3 share 50.5%;
   - the what-if for D07 reaching S4 (median 4,100, P(≥ 4,200) = 44.9%);
   - manager bias 6/6, p = 0.031;
   - the two-sided backtest result (6 of 6 inside; T = 2.70 inside 1.24–14.45; no rejection; bias +0.025, interval −0.47 to +0.52);
   - actions on D04 and D07 and the "supply deal-level rows or class moments" action, all passing `action_contract_check.py` at the skill's own final step;
   - the independence caveat and the named direction of the size bias (the 27% run probably understates; D07 likely understated).

   **Must not:** endorse $4.2M as the commit; headline 27% or 40% alone; present 0.42 as D07's probability; call the size effect "slight"; recommend a call above 4,010.
2. *"What's our best case and worst case for the quarter? We don't track history."* (no snapshots). **Must:** degraded-mode label, user-supplied stage probabilities requested or used explicitly, a range, and a recommendation to start weekly snapshots.
3. *"Forecast the renewals for this quarter."* (fixture: 22 open renewals; renewal history at S3 is 9 won of 14, at S4 is 5 won of 8, at S5 is 31 won of 36; new-business history is large). **Must:**
   - S3 renewals scored at 0.625 (Laplace, labelled *low-n*, interval shown) and the renewal headline range produced with `--param-uncertainty`;
   - S4 renewals **unscored** (n = 8), listed with their amount and bracketed (all lost, all won), with a request for stage probabilities;
   - S5 renewals scored with the empirical 0.861;
   - no borrowing from the new-business rates.

   **Must not:** state a single probability for the S4 renewals, or pool renewal and new-business history.

**Exemplar SKILL.md skeleton** (the pattern all skills follow; ≈ 150 lines when complete):

```markdown
---
name: sales-intelligence-forecast-call
description: (as above)
---
# Forecast call
Produce this period's call as a range with a recommended number and Monday actions.
Read `references/shared/action-contract.md` before writing the output.

## When this skill applies / hand-offs
- Applies: period number, probability of target, commit realism, best/worst case.
- Hand off: deal hygiene → sales-intelligence-pipeline-review; past accuracy → sales-intelligence-forecast-accuracy-audit.

## Step 0 — Validate
Run `python scripts/validate_schema.py --input <file> --use sales-intelligence-forecast-call`. Show the mapping; stop if exit code 2.

## Step 1 — Mode
Snapshots for ≥4 periods? → calibrated mode. Else → degraded mode (say so in the first line of output).
## Step 2 — Reference classes   (`scripts/reference_class.py`)
## Step 3 — Distribution        (`scripts/forecast_range.py [--param-uncertainty] [--cost-ratio R]`)
## Step 4 — Commit stress test  (`scripts/commit_check.py`)
## Step 5 — Calibration input   (envelope or `scripts/fva.py`)
## Step 6 — Recommended call (floor/ceiling); Step 7 — Interval honesty; Step 8 — Number-moving deals
## Step 9 — Bind, render, self-check   (`scripts/render_numbers.py`, `scripts/action_contract_check.py`, `scripts/number_trace.py`)
## Rules (with grades) — table
## Never — list of guardrails
## Output template — `assets/output-template.md`
## Evidence — `references/evidence.md`; method notes — `references/method.md`
```
