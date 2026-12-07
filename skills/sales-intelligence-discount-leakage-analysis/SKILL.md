---
name: sales-intelligence-discount-leakage-analysis
description: "Quantifies price realization and discount leakage from list price to invoice to pocket price: discount depth and dispersion by rep, segment, product and week of the quarter, end-of-period discount spikes, and off-invoice leakage. Use for \"where are we leaking margin?\", \"are reps over-discounting?\", \"do end-of-quarter deals get bigger discounts?\", \"build a price waterfall\", \"who approves the most discounts?\", \"is discounting helping us win?\". Not for comp plan design (use sales-intelligence-incentive-plan-review) or setting list prices."
---
# SalesIntelligence — Discount leakage analysis

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`. Not yet implemented: `discount_by_period_week.py`, `discount_dispersion.py`, `number_trace.py`, `price_waterfall.py`, `render_numbers.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** Show where list price is lost before it reaches pocket price, and which decisions control the loss.

**Method.**
1. **Waterfall** with `price_waterfall.py`: list → on-invoice discounts → invoice → off-invoice items (rebates, free services, payment terms, other) → pocket price. Aggregate and per deal. Margin is computed only if `unit_cost` is present.
2. **Dispersion** with `discount_dispersion.py`: the distribution of pocket-price % of list within comparable cells (product × segment × size band). Report width (P10–P90) and outlier deals.
3. **Timing** with `discount_by_period_week.py`: mean and median discount by week of period with CIs (bootstrapped, seeded). End-of-period uplift with a CI.
4. **Approvals:** the discount distribution by approval level. Flag clustering just under an approval threshold (X).
5. **Win-rate relationship** (if lost deals carry quoted prices): discount band vs win rate. **This is labelled confounded**, because deals at risk get bigger discounts, and the skill proposes a test (e.g. a discount guardrail pilot).
6. **Actions:** approval thresholds, deal-desk rules as If-Then, and a counter-metric for the comp plan (hand-off).

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Measure realised price at "pocket" level, including off-invoice items | Marn & Rosiello (1992), HBR | D·O (practitioner) |
| Incentive timing creates price concessions at period end | Larkin (2014); Oyer (1998) | B·S; B·O |
| Discount vs win-rate associations are confounded by deal risk | Selection logic | M |
| Thresholds and cell definitions | Convention | X |

**Minimum input.** `price_lines` with list and invoice price per deal line, closed_date, product, segment, rep. **Better:** off-invoice items, cost, approval level, quoted prices for lost deals.

**Output.**
1. Waterfall table (and chart spec).
2. Dispersion table.
3. Timing table.
4. Approval clustering.
5. Confounding-labelled win-rate view.
6. Action contract.

**Scripts.** `price_waterfall.py`, `discount_dispersion.py`, `discount_by_period_week.py`, `bootstrap_ci` (sicore). Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- No claim that reducing discounts will not hurt win rate without a test.
- Never recommends coordinating prices with competitors or sharing price information with them (antitrust).
- Margin only with cost data.
- Individual rep figures anonymised by default.

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
