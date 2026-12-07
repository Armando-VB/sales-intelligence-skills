# sales-intelligence-incentive-plan-review: specification excerpt

Detailed specification and test scenarios for `sales-intelligence-incentive-plan-review`.

**Job.** Predict and detect the behaviour a plan rewards, compared with what the company hopes for, and propose mitigations.

**Method.**
1. Encode the plan into `plan_params.json` (rates, tiers, thresholds, caps, period, SPIFFs, clawbacks) and confirm it with the user.
2. **Payout simulation** with `payout_simulator.py`: last year's closed deals (or synthetic distributions) → payout per rep, cost of sales %, and the marginal payout per extra $ near each threshold.
3. **Timing-gaming test** with `period_end_spike.py`: the share of bookings in the final 2 weeks of each period vs the expected share under uniform timing, and pull-in/push-out patterns around thresholds (close dates moving across period boundaries in snapshots).
4. **Discount-timing test:** the mean discount by week of period (shared with sales-intelligence-discount-leakage-analysis).
5. **Behaviour map (Kerr table):** for each plan feature, the behaviour rewarded, the behaviour hoped for, the evidence, and the counter-measure (e.g. annual true-up, smoothing, clawback, discount-adjusted credit).
6. **Recommendations:** each with expected direction of effect, evidence grade, and a **pilot or holdout design** where feasible.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| People do what is rewarded, not what is hoped for | Kerr (1975) | C·O |
| Non-linear (accelerating) commissions led enterprise-software reps to game deal timing and give price concessions | Larkin (2014) | B·S |
| Fiscal-year-end incentive contracts produce sales spikes and timing manipulation | Oyer (1998) | B·O |
| Quotas, bonuses and overachievement commissions affect effort; the structure matters | Chung, Steenburgh & Sudhir (2014) | B·S |
| Lump-sum bonuses can raise effort rather than only shift timing | Steenburgh (2008) | B·S |
| Goal thresholds increase unethical behaviour near the threshold | Schweitzer et al. (2004); Ordóñez et al. (2009) | B·L; C·O |
| Payout arithmetic | Identity | M |

**Minimum input.** The plan document or its parameters, plus ≥ 1 year of closed deals with rep, amount and closed_date. **Better:** snapshots (to see close-date moves), discounts, quotas per rep.

**Output.**
1. Decision summary.
2. Payout simulation table and curve (via sales-intelligence-executive-sales-brief).
3. Gaming-risk table with local tests (spike ratio, CI).
4. Kerr behaviour map.
5. Recommendations with grades and pilot design.
6. Action contract.

**Scripts.** `payout_simulator.py`, `period_end_spike.py`, `discount_by_period_week.py`, `wilson`. Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Not legal, tax or payroll advice.
- Never computes official payouts.
- Anonymises reps in outputs by default.
- Labels any predicted behavioural effect with its grade.
- A spike at period end is described as *consistent with* gaming, not proof (customers' fiscal cycles produce spikes too).

**Tests.**
1. *"Here's our FY plan: 2× accelerator above 100%, quarterly quotas. Reps seem to hold deals. Is it the plan?"* **Must:** spike test numbers, Larkin and Oyer cited with grades, the Kerr table, the alternative explanation (buyer timing), and a mitigation plus pilot.
2. *"Design a SPIFF to push our new product this quarter."* **Must:** the hoped-for vs rewarded behaviour, a counter-metric (e.g. 90-day retention of SPIFF deals), and cannibalisation and timing risks.
3. *"Should we cap commissions?"* **Must:** a simulation of the cap's effect on top earners and on timing incentives near the cap, with the evidence and its limits.
