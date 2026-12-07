# sales-intelligence-crm-data-readiness: specification excerpt

Detailed specification and test scenarios for `sales-intelligence-crm-data-readiness`.

**Job.** Decide whether the data can support a named use, and what must be fixed first. Quality is judged as *fitness for use*, not in the abstract.

**Method.**
1. Ask for, or infer and confirm, the intended use(s). Load the required fields per use from `references/use-requirements.md`, a matrix of the 14 other skills × fields × tier.
2. Run `profile_quality.py`, which measures five dimensions per field:
   - **completeness**: % non-null, overall and among open deals in late stages;
   - **validity**: stage in the declared list, amount > 0, parseable dates, currency consistency;
   - **consistency**: closed_date before created_date, won deals with a future close date, stage moving backwards across snapshots, amount changes > 50% (X);
   - **timeliness**: % of open deals with `last_activity_date` older than N days (X, default 30), and close dates in the past while still open;
   - **uniqueness**: duplicate opportunity IDs, and duplicate accounts by normalised name.
3. Run `history_check.py` to establish whether snapshots exist, their grain and span (number of complete periods), and whether lost and disqualified deals are retained (the survivorship test: the share of closed deals that are lost should be > 0, and the skill warns if it is under 10%, X).
4. Give a verdict per intended use: **Ready / Ready with caveats / Not ready**, using the thresholds in `use-requirements.md`, all X and configurable. Example: sales-intelligence-forecast-call needs Tier 2 with ≥ 4 complete periods, else it runs in degraded mode.
5. Build the fix list, ranked by how many intended uses each fix unblocks. Each fix is an If-Then rule for the source process (e.g. "If an opportunity enters S3 without `next_step_date`, then the CRM validation rule blocks save. Owner: CRM admin").

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Data quality is multi-dimensional and judged by consumers' use (accuracy, completeness, timeliness, consistency…) | Wang & Strong (1996) | B·O |
| Data creates value when coupled to decisions, so the audit is per use, not generic | Brynjolfsson, Hitt & Kim (2011) | C·O (working paper; correlational) |
| Won-only or purged-loss data biases every rate upward | Survivorship (definition) | M |
| Thresholds for "ready" | Repository convention | X |

**Minimum input.** A Tier 1 `opportunities` export with ≥ id, stage, amount, close_date, status. **Better:** snapshots and the field list from the user's CRM.

**Output.** A readiness matrix (use × verdict × blocking reasons), a field scorecard (dimension × %), the history summary, the ranked fix list, and the action contract.

**Scripts.** `validate_schema.py`, `profile_quality.py`, `history_check.py`. Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Never imputes or "fixes" values silently. Imputation is not offered at all.
- Refuses to certify forecasting readiness without history. It offers degraded mode instead.
- Flags contact PII columns and recommends dropping them before analysis.
- Does not write back to any CRM.

**Tests.**
1. *"Here's our Q3 opportunity export, can we use it to forecast next quarter?"* (fixture: current-state only, 0 lost deals). **Must:** a "Not ready for sales-intelligence-forecast-call" verdict citing no history and no lost deals (survivorship), a degraded-mode option, and a fix list with an owner per row. **Must not:** a quality "score out of 100" with no per-use verdict.
2. *"Audit our pipeline data quality before the board meeting."* (fixture: 7% duplicate IDs, 40% missing next steps in S3+). **Must:** exact %s from the script, ranked fixes, the cue-based rule for next steps.
3. *"Our pipeline total in the dashboard doesn't match finance's number, why?"* (fixture: mixed currencies plus won deals still open). **Must:** detect the currency mix and status inconsistency with counts. No speculation beyond the data.
