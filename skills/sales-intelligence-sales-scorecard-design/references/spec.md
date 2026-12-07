# sales-intelligence-sales-scorecard-design: specification excerpt

Detailed specification and test scenarios for `sales-intelligence-sales-scorecard-design`.

**Job.** Define what to measure, for which decision, owned by whom, and reviewed when.

**Method.**
1. **Decision inventory**: list the recurring decisions per role (rep, manager, VP, RevOps, Finance) with their cadence.
2. For each decision, define one **lagging** outcome, ≤ 2 **leading** indicators with an explicit hypothesised mechanism, and one **counter-metric** that exposes gaming of the leading indicator.
3. Write a **definition card** per metric: formula, canonical fields (`references/shared/data-dictionary.md`), grain, filters, owner (one), threshold for action, cadence, and the If-Then that fires at the threshold.
4. **Lead-lag check** with `lead_lag_check.py` (if history exists), built so that trending series cannot fake an association (`references/shared/guardrails.md`). For each leading–lagging pair it takes first differences, computes the Spearman correlation at lags 0 to L (L ≤ 2, X), an exact permutation p-value with a Bonferroni correction over the lags, and a bootstrap CI (block length 2, X). With fewer than 12 differenced pairs it refuses ("not testable: 7 pairs < 12"), shows the two series, and asks for a finer grain (weekly or monthly activity and pipeline from the same CRM) rather than correlating a handful of quarters. The result is labelled "association, not cause" and a test is proposed.
5. **Load check:** ≤ 7 metrics per role view (X). Metrics with no decision are removed.
6. **Cadence:** weekly (leading), monthly (forecast quality, price), quarterly (outcomes, OKRs), with progress recorded and visible.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Balance financial (lagging) measures with operational drivers | Kaplan & Norton (1992), practitioner article without disclosed data | D·O |
| Rewarded measures get gamed, so pair each with a counter-metric | Kerr (1975); Campbell (1979) | C·O |
| Monitoring progress improves goal attainment, more so when recorded or public | Harkin et al. (2016) | A·L |
| Two trending series correlate spuriously; use differences | Granger & Newbold (1974) | B·O |
| Specific goals beat vague goals | Mento, Steel & Karren (1987) | A·O |
| Every metric must serve a decision | Brynjolfsson et al. (2011) | C·O (working paper; correlational) |
| ≤ 7 metrics per view; single owner | Convention | X |
| Unverified vendor OKR multipliers (e.g., 3.8×) | Unverified claim | **Excluded** |

**Minimum input.** Team structure, roles and the decisions they make (from the user's description). **Better:** a current metric list and 4+ periods of history.

**Output.**
1. Decision → metric map.
2. Metric definition cards (template in `assets/metric-card.md`).
3. Cadence calendar.
4. Removed-metrics list with reasons.
5. Lead-lag table.
6. Action contract.

**Scripts.** `lead_lag_check.py`, `metric_spec_lint.py` (checks each card for formula, fields, owner, threshold, cadence, counter-metric). Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Never calls a leading indicator "causal" without a test.
- Refuses to cite the unverified OKR statistics.
- Flags activity counts (calls, emails) that have no tested link to outcomes as *vanity unless tested*.

**Tests.**
1. *"We track 40 metrics and nobody acts on them. Fix our sales dashboard."* **Must:** a decision inventory, ≤ 7 metrics per role, a counter-metric for each leading metric, owners, a removal list.
2. *"Set Q1 OKRs for the sales org."* **Must:** specific measurable KRs with single owners, weekly progress recording, and a goals-gone-wild caution on stretch KRs. **Must not:** the 3.8× statistic.
3. *"Is 'meetings booked' a good leading indicator for us?"* Fixture A: 8 quarterly points, both series trending up. **Must:** refuse to report a correlation (7 differenced pairs < 12), show the two series, explain that trending series correlate with no link, and ask for weekly or monthly data. Fixture B: the same data at weekly grain (52 points). **Must:** the difference-based result at lags 0 to 2 with the Bonferroni-adjusted p and CI, "association, not cause", a counter-metric (e.g. meeting-to-opportunity rate) and a test design. **Must not:** a correlation computed on levels.
