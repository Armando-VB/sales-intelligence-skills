# Action contract (closing section of every output)

Basis: implementation intentions (If-Then plans) improve goal attainment, d = 0.65 across 94 tests (Gollwitzer & Sheeran, 2006, **A·L**). Monitoring progress improves attainment, with larger effects when progress is reported or recorded (Harkin et al., 2016, **A·L**). The business value of data comes from coupling it to decisions (Brynjolfsson et al., 2011, **C·O**, a working paper, correlational).

```markdown
## Decision summary            (≤ 3 sentences: finding → recommended decision → confidence)
## Actions                     (≤ 7 rows; table)
| # | If (observable cue: field/event + threshold) | Then (specific action) | Owner (one role or name) | By (date or cadence) | Check (how we'll know) |
## Evidence                    (rule → source → grade·domain; Local: statistic, n, p/CI)
## Assumptions & data caveats  (incl. degraded mode, conventions used)
## What would change this      (the 1–3 inputs whose change would flip the decision)
```

Validation is done by `action_contract_check.py`. Every skill runs it on its own Actions table before presenting anything (final step). The rules are mechanical so that an author knows exactly what passes:
- **Cue.** Every "If" cell contains (a) at least one *observable token* and (b) a threshold, comparator or state value (`=`, `>`, `<`, `≥`, `≤`, "is still", "moves", "rises", "is posted", or a number; a declared event counts as its own state). An observable token is a canonical field from `references/shared/data-dictionary.md` (written as `field` or through its display alias in `references/shared/cue-aliases.yaml`, e.g. "pushed twice" ↔ `push_count` = 2), a declared event from the same file (`snapshot`, `quarter close`, `actuals posted`, `deal created`, `stage change`), or a script output path (`inputs.mode`, `results.*`, with display aliases such as "the reference-class P50" ↔ `results.reference_class.p50`). A cue about something the data dictionary cannot record (e.g. "no close plan agreed") fails; the skill must either use a field that exists or first add the field as an action.
- **Owner.** Exactly one role or name: no "and", "/", "," or parenthesised second role in the Owner cell. A second party (e.g. an auditor) gets its own row.
- **By.** A date (absolute, or relative as `wk N`, `Mon`–`Sun wk N`) or a cadence from the list {daily, weekly, weekly at each snapshot, monthly, quarterly, per occurrence}, optionally followed by a parenthesised detail. "Standing rule" and "ongoing" fail.
- **Then.** Not a vague verb alone ("improve", "focus on", "optimise", "review").
- ≤ 7 actions (convention X).

Single ownership is a convention (X). Its evidential neighbour is Harkin's recording and reporting effect.
