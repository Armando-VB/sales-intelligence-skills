# Win / Loss & No-Decision Coding Codebook

> **Mandatory labelling & bias rules:**
> 1. Any classification produced by an AI model from free-text notes or interview transcripts MUST be labelled **model-coded**.
> 2. Rep-entered loss reasons are flagged as subject to **self-serving attribution bias** (Mezulis et al., 2004, **A·L**).
> 3. Buyer interview explanations are flagged as subject to **introspection limits** (Nisbett & Wilson, 1977, **B·L**).
> 4. When human coders are available, double-code a sample of `n >= 20` deals and compute inter-rater agreement (Cohen's kappa).

## Primary Outcome Categories (from `status`)
- `won`: closed-won in period.
- `lost`: closed-lost to an explicit competitor or internal alternative.
- `no_decision`: stalled, deferred, budget frozen, or status quo retained.
- `disqualified`: exited prior to or at qualification (include from declared qualifying stage onward; report exclusion funnel).

## Reason Codes (Assign 1 primary code; optional secondary code)

| Code | Category | Inclusion Criteria | Exclusion / Disambiguation |
|---|---|---|---|
| `PRICE_TOTAL` | Price / Budget | Buyer cites total price, TCO, or budget ceiling vs. alternatives | Use `TERMS_COMMERCIAL` if price level accepted but payment/contract terms blocked |
| `TERMS_COMMERCIAL` | Commercial / Legal | Payment schedule, liability caps, procurement, or SLA terms blocked close | Not for headline price objections (`PRICE_TOTAL`) |
| `PRODUCT_GAP` | Capability / Product Gap | Missing required functional capability, integration, or compliance certification | Specify exact capability; verify against product roadmap |
| `COMP_POSITIONING` | Competitive Advantage | Competitor won on stronger perceived fit, incumbent relationship, or bundle | Must name competitor when known |
| `STATUS_QUO_PRIORITY` | No Decision / Priority Shift | Buyer chose not to act ("do nothing", competing internal initiative, reorg) | Use instead of `lost` when no competitor was selected |
| `CHAMPION_ACCESS` | Buying Group / Sponsor Loss | Champion left, lacked authority, or economic buyer was never engaged | Observable evidence only (stakeholder change/absence) |
| `TIMING_DELAY` | Timing / Slip | Project postponed to future quarter without cancellation | Track whether deal reopened vs. abandoned |
| `VALUE_CASE` | ROI / Business Case | Buyer unconvinced of incremental value relative to switching cost | Distinct from pure budget unavailability (`PRICE_TOTAL`) |
| `TRUST_EXECUTION` | Sales Execution / Trust | Missed follow-ups, poor POC execution, or implementation risk concerns | Flag clearly; check against deal-stage notes |
| `OTHER_UNCLEAR` | Unclear / Insufficient Notes | Notes too sparse or generic (e.g., "went dark") to assign a specific code | Do not guess causes from vague text |
