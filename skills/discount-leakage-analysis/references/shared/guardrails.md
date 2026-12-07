# Shared causal and statistical guardrails (`references/shared/guardrails.md`)

| Guardrail | What the skill does | Basis |
|---|---|---|
| Correlation is not a lever | Never turn "deals with X win more" into "do more X" without saying it is confounded and proposing a test or holdout | Selection bias (Heckman, 1979, M); controlled experiments (Kohavi, Tang & Xu, 2020, a method book, D: used for wording, never as the sole basis) |
| Survivorship | Reject won-only data for rates (see `references/shared/data-dictionary.md`) | M |
| Regression to the mean | Extreme one-period performance (rep, segment, month) is expected to move back toward the average. Use multiple periods before diagnosing | Barnett, van der Pols & Dobson (2005), M |
| Simpson's paradox and mix | Compare rates within strata (segment, size band) or mix-standardised | M |
| Small samples | Report n and a CI for every rate (Wilson interval). Below the configured minimum n (X, default 30) the rate is labelled **low-n** (10 ≤ n < 30) or **unscored** (n < 10) | Wilson (1927), M |
| Overlapping classes | Reference classes form a mutually exclusive, collectively exhaustive partition. A cell is split only when every sibling cell has n ≥ 30 | M |
| Count vs dollar weights | Every rate names its weight (count-based vs dollar-weighted). Deal probabilities are per-deal (count-based or size-adjusted). A dollar-weighted rate is never presented as a deal's probability; it appears only as the labelled size-advantage sensitivity | M |
| Opportunity type | Reference classes are computed per `opp_type`. New-business, expansion and renewal rates are never pooled | M |
| Many cells (multiple comparisons) | Any output that tests ≥ 5 cells (segments × dimensions, reps × components, candidate indicators) declares the family of tests first and prints m, the number of tests. It compares each cell with the rest of the population using Fisher's exact test or a two-proportion z test (rates) or a permutation test (other statistics), and controls the false discovery rate with Benjamini–Hochberg at q = 0.10 (X). Cells that fail are listed once as *exploratory, not distinguishable after correcting for m tests*. A finding may be labelled *tested* only if it also holds in a later period or in an experiment | Benjamini & Hochberg (1995), M |
| Trending series | Two series that both trend correlate strongly with no link. Lead-lag and every time-series association are computed on first differences (period-on-period change), tested by a permutation test with a Bonferroni correction over the lags examined (L ≤ 2, X), and refused when fewer than 12 differenced pairs exist (X). The output then shows the series and asks for a finer grain | Granger & Newbold (1974), B·O (single simulation and empirical study); Bonferroni correction, M |
| Gaming of measures | Any metric that is rewarded gets a counter-metric | Kerr (1975), C·O; Campbell (1979), C·O |
| No invented numbers | Every number traces to user-supplied input or implemented script output (`number_trace.py` enforcement is planned for v0.2) | X |
| Precision | Probabilities shown to whole percentage points, money to 3 significant figures in summaries. Scripts keep full precision | X |
| Privacy | Analyse people by ID. Warn on contact PII. Do not produce individual rankings for HR decisions | X |
