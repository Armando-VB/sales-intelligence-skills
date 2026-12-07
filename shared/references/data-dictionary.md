# Data dictionary (canonical fields; every skill maps user columns onto these)

`validate_schema.py` maps user headers to canonical names with fuzzy matching. It prints the mapping for the user to confirm, and stops with exit code 2 if required fields for the requested step are missing. **It never invents a column.**

**Tier 1: current state**

| Table | Key fields (type) |
|---|---|
| `opportunities` | `opportunity_id` (str), `account_id`, `owner_id`, `opp_type` {new_business, expansion, renewal; default new_business, never inferred from names}, `created_date` (date), `stage` (ordered category), `stage_entered_date` (date), `amount` (number, single currency or with `currency`), `close_date` (date), `forecast_category` {commit, best_case, pipeline, omitted}, `status` {open, won, lost, no_decision, disqualified}, `closed_date`, `loss_reason` (text/category), `competitor`, `segment`, `source`, `product`, `next_step_date`, `last_activity_date`, `push_count` (int, optional if derivable) |
| `targets` | `period`, `scope` (company/team/territory/rep), `scope_id`, `target` |
| `reps` | `owner_id`, `role`, `manager_id`, `segment`, `territory`, `start_date`, `end_date`, `ramp_months` |
| `accounts` | `account_id`, `segment`, `industry`, `employees` or size band, `arr`, `customer_since`, `renewal_date`, optional health signals |

**Tier 2: history** (required for calibration, reference classes, slip and FVA)

| Table | Key fields |
|---|---|
| `opportunity_snapshots` | `snapshot_date`, `opportunity_id`, `stage`, `amount`, `close_date`, `forecast_category`, `status`, `owner_id` (weekly is the default grain) |
| `forecast_submissions` | `period`, `week_of_period`, `level` {naive, model, rep, manager, exec}, `scope_id`, `value`, optional `p10`/`p90`, `reason_code` |
| `actuals` | `period`, `scope_id`, `value` |
| `interventions` | `account_id`, `intervention`, `date`, `treated` {0,1}, `assignment` {random, chosen}, `outcome` {0,1 or value}, `outcome_date` |
| `price_lines` | `opportunity_id`, `product`, `list_price`, `invoice_price`, `on_invoice_discount`, off-invoice items (`rebate`, `free_services_value`, `payment_terms_cost`, `other`), optional `unit_cost`, `approval_level`, `closed_date` |
| `activity_log` / `usage_log` | `user_id`, `date`, `event_type` {meeting, call, email, task, login, record_update, …; the list is user-mapped}, `object_id` (opportunity or account id) |
| `series` (sales-intelligence-run-rate-sales-forecast) | `series_id`, `period`, `value` |

**Derived fields**, computed by `sicore/derive.py` and never by hand: `days_in_stage`, `push_count` (from snapshot close-date changes), `in_period_won` (won with `closed_date` inside the period dated at the snapshot), `slip` (eventual win closed after the period), and `period_week`: a signed integer, the week of the snapshot counted from the first week of the period in which the deal's `close_date` falls (week 1 is that period's first week, week 0 the last week before it). A deal dated to the current period and seen in week 7 of a 13-week quarter has `period_week` = 7. A deal dated to next quarter and seen in the same week has 7 − 13 = −6, and one dated two quarters out has −19. The calendar comes from `--fiscal-calendar` (default: calendar quarters, X).

**Population rule** (survivorship; M): any rate computed from closed deals includes **lost, no-decision and (from a declared stage onward) disqualified** deals. A file that contains only won deals is rejected for rate calculations.
