---
name: sales-intelligence-forecast-accuracy-audit
description: "Audits how accurate and biased past sales forecasts were and whether each step of the forecast process (statistical baseline, rep roll-up, manager override, executive call) added or destroyed accuracy versus a naive benchmark (forecast value added). Use when someone asks \"how accurate has our forecast been?\", \"are manager adjustments helping or hurting?\", \"are our reps sandbagging or happy-ears?\", \"do our commit categories mean anything?\", \"should we use a more sophisticated forecasting model / AI forecasting?\", or wants calibration of deal probabilities. Produces accuracy, bias, calibration and FVA tables plus process changes. Not for producing this period's number (use sales-intelligence-forecast-call) or for changing why people ignore or override a tool (use sales-intelligence-sales-adoption-diagnosis)."
---
# SalesIntelligence — Forecast accuracy audit

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`, `fva.py`. Not yet implemented: `accuracy.py`, `backtest.py`, `calibration.py`, `number_trace.py`, `override_split.py`, `render_numbers.py`, `sbc_classify.py`, `simple_forecasts.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** A retrospective quality audit of the forecasting *process*. It produces the calibration envelope that sales-intelligence-forecast-call consumes, and it is the gate for any proposal to use a more complex forecasting model.

**Method.**
1. Assemble `forecast_submissions` × `actuals` at a fixed week of period (or several weeks, to show error by horizon).
2. **Accuracy and bias** per level with `accuracy.py`:
   - MAE in currency;
   - MAPE when all actuals are > 0 and not near zero; otherwise WAPE or a scaled error;
   - mean signed % error (bias);
   - the count of over- vs under-forecasts with a two-sided sign test.
3. **FVA** with `fva.py`: error(previous level) − error(this level) along the process chain naïve → model → rep → manager → exec, plus pairwise win counts with sign tests. **The naïve benchmark must be defined explicitly:** last period's actual, or the same period last year if there are ≥ 5 periods and seasonality.
4. **Override direction** with `override_split.py`: when deal- or rep-level adjustments are available, split them into upward and downward, small and large (size threshold X, default 10% of the pre-adjustment value). Report the FVA of each cell (Fildes pattern).
5. **Calibration of probabilities** with `calibration.py`: when per-deal probabilities exist (stage probability or rep-entered %), compute the Brier score with Murphy decomposition (reliability, resolution, uncertainty), a reliability table by probability bin with Wilson CIs, and **forecast-category realisation** (value share of Commit and Best case realised in period).
6. **Interval coverage**: if P10/P90 were submitted, report the share of periods whose actual fell inside, with a Wilson CI vs the nominal 80%.
7. **Cost of error** (optional): with a user-supplied over/under cost ratio, compute the expected linear-linear loss per level. Note that FVA on accuracy alone ignores error cost (FVA on accuracy alone ignores asymmetric over/under error cost).
8. **Complexity gate:** a more complex method (ML, a vendor "AI forecast") is recommended only if it shows positive FVA over the simple model **out of sample** on the user's own history, with the uncertainty stated. Without that evidence the default is the simple model.
9. **Process changes:**
   - remove or restrict steps with negative FVA and a significant bias;
   - make overrides reason-coded;
   - set an override band;
   - write the calibration envelope.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Compare every step against a naïve benchmark (FVA) | Gilliland (2010), practitioner method | D (logic is M) |
| Many real forecasts are worse than naïve (52% of forecasts in Morlidge's 9 datasets, ~17,500 products) | Morlidge (2014) | C·O |
| Complex methods on average did not improve accuracy in 25 papers with quantitative comparisons (+27% error); "simple" means understandable to decision-makers. A structured review with a stated selection procedure | Green & Armstrong (2015) | A·O |
| In M4 (100,000 series) pure ML did poorly and combinations or hybrids won. In M5 (42,840 Walmart SKU series) LightGBM-based methods dominated. Each is one competition, and **neither is B2B deal forecasting**, so neither transfers directly. Cited only as context for the complexity gate | Makridakis et al. (2020; 2022) | B·O each |
| Small and upward adjustments hurt; large ones can help | Fildes et al. (2009) | B·O |
| Judgemental forecasting biases and remedies | Lawrence et al. (2006), narrative review | C·O |
| Brier score and its decomposition for probability calibration | Brier (1950); Murphy (1973) | M |
| Scaled and percentage error measures and their failure modes | Hyndman & Koehler (2006) | M |
| Showing a model's errors without comparison can trigger algorithm aversion, so always show model and human errors side by side | Dietvorst et al. (2015); Logg et al. (2019) | B·L |
| Bounded, logged overrides | Dietvorst et al. (2018) | B·L |
| Asymmetric cost of error | Granger (1969) | M |

**Minimum input.** ≥ 4 periods of (submitted forecast per level, actual) (X). **Better:** ≥ 8 periods, per-deal probabilities, an override log.

**Output.**
1. Decision summary.
2. Accuracy and bias table.
3. FVA waterfall table (levels × error × FVA × sign-test p).
4. Override-direction matrix.
5. Calibration table.
6. Interval coverage.
7. Complexity-gate verdict.
8. Action contract.
9. `calibration` envelope.

**Scripts.** `accuracy.py`, `fva.py`, `override_split.py`, `calibration.py`, `sbc_classify.py`, `simple_forecasts.py` (benchmarks for run-rate audits), `backtest.py` (rolling-origin evaluation for any candidate method the user supplies forecasts for). Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Never presents the Newell Rubbermaid figures or a "300,000 forecasts" claim (unverified vendor/anecdotal claims).
- Never ranks levels on n < 4 periods.
- Says "not distinguishable" when the sign test is not significant.
- Does not recommend firing or blaming individuals. It recommends process changes.
- States the domain caveat whenever M4/M5 are mentioned.

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
