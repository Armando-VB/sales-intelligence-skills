import action_contract_check as acc

HEAD = "| # | If (observable cue) | Then | Owner | By | Check |\n|---|---|---|---|---|---|\n"
GOOD = HEAD + """| 1 | D04: `push_count` = 2 and `last_activity_date` 19 days ago (> 14, X) | Move D04 out of Commit and re-date its close date to next quarter | Regional manager for D04 | Fri wk 7 | `forecast_category` of D04 in the Friday snapshot |
| 2 | D07 (900k): `stage` is still S3 in the Friday wk 7 snapshot | VP Sales requests a sponsor-to-sponsor call. D07 stays out of Commit until `stage` = S4 | VP Sales | Tue wk 8 | meeting event on D07 |
| 3 | Any deal with `forecast_category` = commit has its `close_date` moved (its `push_count` rises) | It is moved out of Commit | RevOps lead | Weekly at each snapshot (Fridays) | Snapshot diff report |
| 4 | The Thursday call to the CEO differs from the reference-class P50 by > 5% (X) | The difference is entered in `forecast_submissions` with a `reason_code` | VP Sales | Thu wk 7 | A `forecast_submissions` row for Q3 wk 7 |
| 5 | Quarter close: Q3 `actuals` posted | Run sales-intelligence-forecast-accuracy-audit on the model, rep, manager and VP levels | RevOps lead | Quarterly (week 1 after close) | Audit envelope filed |
| 6 | `inputs.mode` = summary in this run | Export the week-7 deal-level snapshot rows | RevOps lead | Mon wk 8 | Next run reports `inputs.mode` = snapshot |
"""

def test_golden_table_passes():
    rows, problems = acc.check(GOOD)
    assert len(rows) == 6 and problems == []

def test_mutants_fail():
    for old, new in [("| VP Sales | Tue wk 8", "| VP Sales (author), RevOps (audit) | Tue wk 8"),
                     ("Weekly at each snapshot (Fridays)", "Standing rule"),
                     ("D07 (900k): `stage` is still S3 in the Friday wk 7 snapshot", "D07 has no mutually agreed close plan logged")]:
        _, problems = acc.check(GOOD.replace(old, new))
        assert problems, old

def test_more_than_seven_rows_fail():
    row = "| 1 | `stage` = S3 | Call the sponsor | VP Sales | Fri wk 7 | x |\n"
    assert acc.check(HEAD + row * 8)[1]
