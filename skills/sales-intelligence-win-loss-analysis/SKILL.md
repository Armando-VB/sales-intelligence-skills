---
name: sales-intelligence-win-loss-analysis
description: "Analyses why deals are won, lost or end in no decision, using closed-opportunity data and, if available, loss reasons, interview notes or call notes: win rates by segment, competitor, deal size, source and rep with confidence intervals, mix-adjusted comparisons, and coded loss reasons with their known biases. Use for \"why are we losing deals?\", \"win rate against competitor X\", \"what do our won deals have in common?\", \"analyse our loss reasons\", \"win/loss report for the quarter\", \"why did our win rate drop?\". Not for coaching a specific rep (use sales-intelligence-rep-coaching-plan) or pricing analysis (use sales-intelligence-discount-leakage-analysis)."
---
# SalesIntelligence — Win loss analysis

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.2).** Implemented and tested: `action_contract_check.py`, `validate_schema.py` (with `--csv`, `--map`, `--meta`, `--mode`, `--unit`, `--date-format`, `--opp-type-map`). Not yet implemented: `kappa.py`, `number_trace.py`, `reason_tally.py`, `render_numbers.py`, `stratified_rates.py`, `win_rates.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** An honest explanation of outcomes across deals, separating what the data shows from what people say.

**Method.**
1. **Population:** closed deals in the window that reached the qualifying stage (user-declared, default S2), including lost and no-decision. Report the funnel of exclusions.
2. **Rates** with `win_rates.py`: win rate overall and by segment, competitor, size band, source and product, each with a Wilson CI. Cells with n < 30 (X) are marked "low-n" (10–29) or "insufficient" (< 10). The family is declared up front: the dimensions (default segment, competitor, size band, source, product; the user may drop any) and every level of each. Each cell is compared with the rest of the population (Fisher exact or two-proportion test) and all m comparisons go through the Benjamini–Hochberg adjustment (q = 0.10, X, `references/shared/guardrails.md`). The output prints m.
3. **Mix adjustment** with `stratified_rates.py`: when comparing periods or groups, standardise by segment and size mix. A win-rate drop can be pure mix.
4. **Change decomposition:** split a change in win rate into a mix effect and a within-segment rate effect.
5. **Reasons:**
   - rep-entered loss reasons are tallied with `reason_tally.py` and flagged as subject to self-serving attribution;
   - buyer interview reasons are flagged as subject to introspection limits;
   - free-text notes are coded with a codebook (`assets/loss-codebook.md`) by the model, and the output marks them **model-coded**;
   - if a human codes a sample of ≥ 20 (X), `kappa.py` reports agreement.
6. **Findings:** only cells that pass the Benjamini–Hochberg step are findings. They are ranked by their contribution to the win-rate gap, (cell rate − rest rate) × cell share, with CIs. Cells that fail are listed once as *exploratory* with the raw p and m. Each finding is labelled *observed association*, *hypothesis* or *tested*, and *tested* only after a later period or an experiment confirms it.
7. **Actions:** tests to run (e.g. a competitive battle-card pilot with a comparison group), not causal claims.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Include losses and no-decisions; exclude nothing silently | Survivorship | M |
| CIs for proportions; minimum n | Wilson (1927) | M; X |
| Self-reported reasons for one's own outcomes skew self-serving | Mezulis et al. (2004) meta-analysis | A·L |
| People's verbal reports about the causes of their choices are often inaccurate | Nisbett & Wilson (1977) | B·L |
| Group comparisons can reverse under mix (Simpson) | Identity | M |
| Agreement between coders | Cohen (1960) | M |
| Associations are not levers; test before scaling | Kohavi et al. (2020), method book | D |
| With many cells compared, control the false discovery rate | Benjamini & Hochberg (1995) | M |

**Minimum input.** Closed opportunities with status (won/lost/no_decision), closed_date, amount, segment. **Better:** competitor, source, loss_reason, stage reached, notes or interview transcripts.

**Output.**
1. Decision summary.
2. Win-rate tables with CIs.
3. Mix-adjusted comparison.
4. Reasons table with bias flags.
5. Findings ranked with labels.
6. Test proposals.
7. Action contract.

**Scripts.** `win_rates.py`, `stratified_rates.py`, `reason_tally.py`, `kappa.py`, `validate_schema.py`. Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Refuses won-only data.
- Never states that a feature *causes* wins.
- Marks model-coded reasons.
- Does not single out individual reps' losses; that routes to sales-intelligence-rep-coaching-plan when the user asks.

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
