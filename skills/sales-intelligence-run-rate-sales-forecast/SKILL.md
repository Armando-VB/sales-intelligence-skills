---
name: sales-intelligence-run-rate-sales-forecast
description: "Forecasts sales volume or revenue for products, territories, channels, distributors or SKUs from historical time series when there is no deal pipeline to score. Classifies each series' demand pattern (smooth, erratic, intermittent, lumpy), picks simple benchmark methods by out-of-sample accuracy (naive, seasonal naive, exponential smoothing, Croston/SBA) and gives empirical prediction intervals, per series and in total. Use for \"forecast next quarter's units for our distributor territories\", \"monthly revenue forecast by product line\", \"sell-through forecast by channel\", \"we have no CRM deals, how do we forecast?\", \"which of our products have intermittent demand?\". Not for a deal-based quarter call from an opportunity pipeline (use sales-intelligence-forecast-call) or for judging whether past forecasts or an ML or vendor model add value (use sales-intelligence-forecast-accuracy-audit)."
---
# SalesIntelligence — Run rate sales forecast

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`. Not yet implemented: `aggregate_intervals.py`, `backtest.py`, `number_trace.py`, `render_numbers.py`, `sbc_classify.py`, `simple_forecasts.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** The period forecast for run-rate (transactional, channel, distributor, recurring-unit) businesses, where sales arrive as volumes per period rather than as deals with stages.

**Method.**
1. Validate the `series` table (series_id, period, value). Declare the grain and the horizon h. Count complete seasonal cycles per series. Seasonal methods need ≥ 2 full cycles (X). Series with < 6 periods (X) are **unscored**: listed, excluded from the method selection, and the user is asked for an analogue series or a judgemental figure, which is labelled as such.
2. **Demand-pattern classification** with `sbc_classify.py`: average inter-demand interval (ADI) and squared coefficient of variation of non-zero demand sizes (CV²), with the cut-offs ADI = 1.32 and CV² = 0.49 into smooth, erratic, intermittent and lumpy.
3. **Candidate methods** with `simple_forecasts.py`, per class: smooth and erratic → naïve, seasonal naïve (if seasonal), simple exponential smoothing; intermittent and lumpy → Croston and SBA (the bias-corrected Croston), plus naïve as benchmark.
4. **Selection by out-of-sample accuracy** with `backtest.py` (rolling origin, the last min(h × 3, ⌊n/3⌋) periods as origins, X): MASE per method (scaled by the in-sample naïve error, which handles zeros), with MAE alongside. Choose the lowest MASE; when two methods are within 5% (X), choose the simpler. Report the FVA of the chosen method against naïve.
5. **Prediction intervals** with `simple_forecasts.py --intervals`: empirical P10/P90 from the rolling-origin errors at each horizon (no normality assumption). Values are floored at zero for volumes.
6. **Total across series** with `aggregate_intervals.py`: the total point forecast is the sum of series forecasts. The total's interval is computed by resampling whole **periods** of rolling-origin errors jointly across series (keeping their correlation), never by summing series P10s and P90s.
7. **Complexity gate:** the skill does not fit ML models. If the user asks for one, or has vendor forecasts, it hands off to sales-intelligence-forecast-accuracy-audit, whose gate requires positive out-of-sample FVA on the user's own history.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Classify demand patterns by ADI and CV² to choose between smoothing and intermittent-demand methods | Syntetos, Boylan & Croston (2005) | B·O |
| Croston's method for intermittent demand, and its bias-corrected variant (SBA) | Croston (1972); Syntetos & Boylan (2005) | M; B·O |
| Scaled errors (MASE) for series with zeros; percentage errors fail there | Hyndman & Koehler (2006) | M |
| Prefer simple methods unless a complex one wins out of sample on your data | Green & Armstrong (2015), comparative-method evidence | A·O |
| M4 and M5 as context: M5 (retail unit sales) is the closest domain, and there LightGBM-based methods won, which is why the gate is empirical rather than a ban | Makridakis et al. (2020; 2022) | B·O each |
| Interval of a sum from joint resampling, not from summed quantiles | Probability (quantiles are not additive) | M |
| Cycle, history-length and tie thresholds | Convention | X |

**Minimum input.** `series` with ≥ 12 periods for at least one series (X). **Better:** ≥ 2 full seasonal cycles, known promotions or price changes as an event list, and past submitted forecasts (for the audit hand-off).

**Output.**
1. Decision summary (total forecast with P10–P90, and what drives the uncertainty).
2. Class table (series × ADI × CV² × class).
3. Method selection table (series × chosen method × MASE vs naïve × FVA).
4. Forecast table (series × horizon × P10/P50/P90) and the total with its joint interval.
5. Unscored series list.
6. Action contract.

**Scripts.** `sbc_classify.py`, `simple_forecasts.py`, `backtest.py`, `aggregate_intervals.py`. Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Never recommends ML or "AI" models; routes that question to sales-intelligence-forecast-accuracy-audit.
- Never sums series quantiles to get a total interval.
- Never uses MAPE on series with zero periods.
- Never fills an unscored series with an invented number.
- Does not forecast from deals; a request that includes an opportunity pipeline goes to sales-intelligence-forecast-call.
- Uses Syntetos–Boylan–Croston (ADI / CV²) demand classification rather than unvalidated generic CV tiers.

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
