# Field requirements per intended use

Derived from each skill's *Minimum input* paragraph (v0.1.0). Thresholds for Ready / Ready with caveats / Not ready are X (configurable). Tier 1 = current state; Tier 2 = history (see `references/shared/data-dictionary.md`).

| Intended use (skill) | Minimum input and better input |
|---|---|
| sales-intelligence-account-prioritization | An account list with account_id, value (ARR or margin), and a risk or propensity score *or* the signals to build a simple one. **Better:** an `interventions` table with assignment type and outcomes. |
| sales-intelligence-crm-data-readiness | A Tier 1 `opportunities` export with ≥ id, stage, amount, close_date, status. **Better:** snapshots and the field list from the user's CRM. |
| sales-intelligence-discount-leakage-analysis | `price_lines` with list and invoice price per deal line, closed_date, product, segment, rep. **Better:** off-invoice items, cost, approval level, quoted prices for lost deals. |
| sales-intelligence-executive-sales-brief | The results to communicate and the audience (CEO, board, VP, team). **Better:** result envelopes with evidence and action blocks. |
| sales-intelligence-forecast-accuracy-audit | ≥ 4 periods of (submitted forecast per level, actual) (X). **Better:** ≥ 8 periods, per-deal probabilities, an override log. |
| sales-intelligence-forecast-call | - *Deal mode:* open opportunities (id, stage, amount, close_date, forecast_category), closed-to-date, target, week of period. - *Calibrated mode* adds `opportunity_snapshots` for ≥ 4 complete periods (X). - *Size-adjusted mode* adds deal-level snapshot rows (amount per historical deal at the same week of period). |
| sales-intelligence-incentive-plan-review | The plan document or its parameters, plus ≥ 1 year of closed deals with rep, amount and closed_date. **Better:** snapshots (to see close-date moves), discounts, quotas per rep. |
| sales-intelligence-market-scenario-planning | The decision, the external development, and the user's options. **Better:** their own payoff estimates and the data sources available for signposts. |
| sales-intelligence-pipeline-review | Open opportunities with id, owner, stage, amount, close_date, and `stage_entered_date` or snapshots. **Better:** 4+ periods of snapshots, `last_activity_date`, `next_step_date`. |
| sales-intelligence-quota-capacity-planning | Target; rep roster (start date, role, segment); productivity history per ramped rep (≥ 4 quarters, X); ramp assumption (history or user). **Better:** attrition history, territory potential proxy, historical attainment per rep. |
| sales-intelligence-rep-coaching-plan | Per-rep opportunity history (created, stages reached, won/lost, amount, dates) for ≥ 3 periods, plus a peer set. **Better:** activity data, call notes, manager observations. |
| sales-intelligence-run-rate-sales-forecast | `series` with ≥ 12 periods for at least one series (X). **Better:** ≥ 2 full seasonal cycles, known promotions or price changes as an event list, and past submitted forecasts (for the audit hand-off). |
| sales-intelligence-sales-adoption-diagnosis | A description of the target behaviour and the context. **Better:** usage logs, a rollout schedule, survey or interview notes. |
| sales-intelligence-sales-scorecard-design | Team structure, roles and the decisions they make (from the user's description). **Better:** a current metric list and 4+ periods of history. |
| sales-intelligence-win-loss-analysis | Closed opportunities with status (won/lost/no_decision), closed_date, amount, segment. **Better:** competitor, source, loss_reason, stage reached, notes or interview transcripts. |
