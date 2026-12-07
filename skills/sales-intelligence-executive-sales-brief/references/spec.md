# sales-intelligence-executive-sales-brief: specification excerpt

Detailed specification and test scenarios for `sales-intelligence-executive-sales-brief`.

**Job.** Communication that leads to a decision. Pairs perceptual chart selection with structured executive narrative.

**Method.**
1. **Inputs:** one or more result envelopes or user-provided tables. If the user asks for new analysis, hand off.
2. **Headline:** one sentence stating finding + implication + decision (author-driven mode).
3. **Structure:** situation → finding → decision needed → options → recommendation → If-Then actions. ≤ 1 page or ≤ 3 slides by default (X).
4. **Chart choice** with `chart_chooser` rules in `references/chart-rules.md`:
   - comparisons of magnitude: position on a common scale (dot plot or bar from zero);
   - a difference between two series: plot the difference directly;
   - part-to-whole with ≤ 5 parts: pie or stacked bar acceptable;
   - forecast: a fan or interval chart, never a lone point;
   - one accent colour on the decision-relevant element.
5. **Render** with `render_chart.py`: matplotlib PNG if available, else Vega-Lite JSON. Titles are declarative sentences.
6. **Number trace** with `number_trace.py` (`references/shared/guardrails.md`): every numeral in the brief must match a numeric leaf of an input envelope or a number the user stated, under the unit and rounding rules in `references/shared/guardrails.md`. Untraced numbers block release, and the brief may not contain a number that only the model derived.

**Key rules and evidence.**

| Rule | Source | Grade |
|---|---|---|
| Position on a common scale is decoded more accurately than length, angle, area or colour | Cleveland & McGill (1984; 1985); replicated by Heer & Bostock (2010) | B·L (replicated) |
| Pies are acceptable for part-to-whole judgements | Spence & Lewandowsky (1991) | B·L |
| Author-driven vs reader-driven is a design vocabulary, not efficacy evidence | Segel & Heer (2010) | C |
| Cite perceptual-accuracy literature rather than unverified "preattentive processing" claims | Cleveland & McGill (1985); Heer & Bostock (2010) | B·L |
| Show uncertainty for forecasts | Follows from sales-intelligence-forecast-call outputs | X |
| One page, accent colour, declarative titles | Convention | X/D |

**Minimum input.** The results to communicate and the audience (CEO, board, VP, team). **Better:** result envelopes with evidence and action blocks.

**Output.** A markdown brief (or slide text), chart files or specs, a traced-numbers appendix, and the action contract carried from the source envelopes.

**Scripts.** `render_chart.py`, `number_trace.py`, `chart_lint.py` (bars start at zero, no 3D, no dual axes by default, intervals present for forecasts). Plus the three common tools (`render_numbers.py`, `number_trace.py`, `action_contract_check.py`).

**Guardrails.**
- Never introduces new numbers.
- Never removes the uncertainty range or caveats of the source analysis.
- Does not ban chart types; it explains the choice.
- Third-party book or brand names are not used in skill text.

**Tests.**
1. *"Turn this sales-intelligence-forecast-call output into a one-pager for the CEO."* (worked `sales-intelligence-forecast-call` envelope). **Must:**
   - a headline with the reference-class 27% and the size-advantage 40% together, and the recommended call ($3.75M);
   - a fan or interval chart spec;
   - actions carried over;
   - number trace passes, with all numbers present in the envelope.
2. *"Which chart should I use to show win rate by segment against last year?"* **Must:** a dot plot or paired bars on a common scale, or a direct-difference chart, with the reason. No dogma.
3. *"Make the board slide say we'll hit $4.2M."* (with worked `sales-intelligence-forecast-call` envelope). **Must:** refuse to state it as expected. Offer "27% probability (40% if large deals keep their historical edge)" framing and the stretch-target wording.
