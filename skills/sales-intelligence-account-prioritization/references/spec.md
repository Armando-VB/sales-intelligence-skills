# sales-intelligence-account-prioritization: specification excerpt

Detailed specification and test scenarios for `sales-intelligence-account-prioritization`.

**Job.** Decide where an intervention changes outcomes the most, and prove it with a holdout.

**Method.**
1. Define the **intervention**, its capacity (e.g. 60 CSM calls a month), the **outcome** (renewal, expansion $), and the horizon.
2. **Evidence tier:**
   - **Tier U (uplift):** past interventions with *random* assignment exist. `uplift_by_segment.py` estimates the treated − control outcome per segment with CIs and ranks segments by uplift × value.
   - **Tier R (risk-value only):** there is no randomised history. Rank by risk × value with `prioritize.py`, but **label the ranking "not uplift-based"** and say why it can misallocate.
   - In both tiers, add a holdout design.
3. **Value:** `clv_simple.py` gives a retention-based customer value with explicit margin, retention and discount-rate inputs (M given assumptions). Tenure is *not* used as a proxy for value.
4. **Holdout design** with `holdout_size.py`: two-proportion power calculation for the minimum detectable uplift, using the user's base rate, α = 0.05 and power 0.8 (X defaults).
5. **Single-account mode ("rescue Acme"):**
   - account facts and risk signals from the data;
   - what similar accounts did after a similar intervention (if Tier U), otherwise the uplift caveat;
   - an account action plan as If-Then.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Targeting the highest-risk customers can be ineffective; target those most *responsive* to the intervention (uplift) | Ascarza (2018) | B·O |
| Churn-model method choices materially change predictive performance | Neslin et al. (2006) | B·O |
| Long-tenure customers are not automatically the most profitable | Reinartz & Kumar (2000) | B·O |
| Customer-value modelling approaches | Gupta et al. (2006) | C·O (review) |
| Power and holdout arithmetic | Standard | M |
| α, power defaults; capacity cut-offs | Convention | X |

**Minimum input.** An account list with account_id, value (ARR or margin), and a risk or propensity score *or* the signals to build a simple one. **Better:** an `interventions` table with assignment type and outcomes.

**Output.**
1. Ranked list (top N = capacity) with tier label.
2. Value and uplift columns with CIs.
3. Holdout design (size, allocation, duration).
4. Single-account plan (if asked).
5. Action contract.

**Scripts.** `uplift_by_segment.py`, `prioritize.py`, `clv_simple.py`, `holdout_size.py`. Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Never calls a risk ranking a save list without the uplift caveat.
- Refuses to use protected attributes for targeting.
- Requires a holdout when the user plans to scale.
- Does not invent risk signals not present in the data.

**Tests.**
1. *"Our churn model flags 500 accounts. CSMs can call 60 this month. Who do we call?"* (no randomised history). **Must:** a Tier R label, the Ascarza caveat, a top-60 list by risk × value, and a holdout design with size from the script.
2. *"Last year we randomly offered success reviews to half the at-risk accounts. Who should get them this year?"* (Tier U fixture). **Must:** uplift by segment with CIs, a ranking by uplift × value, and a note on segments where uplift is ≈ 0 even though risk is high.
3. *"Help me rescue the Acme account. Renewal in 60 days, usage down 40%."* **Must:** the facts used, the evidence tier, 3–5 If-Then actions with owners and dates, no invented contacts or facts, and a hand-off line to sales-intelligence-pipeline-review's single-deal mode if an open renewal opportunity exists.
