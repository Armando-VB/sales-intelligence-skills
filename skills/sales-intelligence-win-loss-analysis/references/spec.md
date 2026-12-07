# sales-intelligence-win-loss-analysis: specification excerpt

Detailed specification and test scenarios for `sales-intelligence-win-loss-analysis`.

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

**Tests.**
1. *"Why did our win rate drop from 28% to 22% this half?"* (fixture where the drop is mostly a mix shift toward enterprise, plus a `source` dimension of 12 randomly assigned labels). **Must:** a mix vs rate decomposition showing most of the drop is mix, CIs, no causal story, the number of tests m printed, and none of the random-source cells reported as a finding (they appear only as *exploratory*).
2. *"Win rate against CompetitorX vs others?"* (n = 19 vs CompetitorX). **Must:** "low-n (n = 19)" with a CI and no ranking claim, and a recommendation on data collection.
3. *"Summarise these 25 loss interview notes."* **Must:** coded reasons with frequencies, the "model-coded" label, introspection and self-serving caveats, and a recommendation that a human double-codes ≥ 20 with kappa.
