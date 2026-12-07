# sales-intelligence-discount-leakage-analysis: specification excerpt

Detailed specification and test scenarios for `sales-intelligence-discount-leakage-analysis`.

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

**Tests.**
1. *"Do our end-of-quarter deals get bigger discounts?"* **Must:** discount by week with CIs, the end-of-period uplift with a CI, Larkin and Oyer cited with grades, and a hand-off to sales-intelligence-incentive-plan-review.
2. *"Build a price waterfall for FY25."* (fixture with rebates and free services). **Must:** an accurate waterfall that sums to list, with off-invoice items shown separately.
3. *"Is discounting helping us win?"* **Must:** the banded win-rate table plus the confounding warning plus a test design. **Must not:** "discounts cause wins".
