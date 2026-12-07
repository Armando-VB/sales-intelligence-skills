---
name: sales-intelligence-executive-sales-brief
description: "Turns sales analysis results into a decision-ready executive brief, QBR or board slide narrative, or chart specification: headline that states the finding and the decision, charts chosen for accurate comparison, uncertainty shown, and every number traced to its source. Use for \"turn this into a one-pager for the CRO\", \"write the board update on pipeline\", \"make a QBR slide\", \"what chart should I use for this?\", \"summarise this analysis for my VP\". Not for doing the underlying analysis (run the relevant analysis skill first)."
---
# SalesIntelligence — Executive sales brief

Read `references/shared/action-contract.md` before writing the output; every output ends with the action contract.

**Execution contract (AI-agnostic).** Read `references/shared/evidence-ladder.md`, `references/shared/guardrails.md`, and `references/shared/action-contract.md` before writing the output. When structured input is available, run the implemented scripts under `scripts/` (`python3 scripts/<name>.py ...`) and use their JSON stdout verbatim. For any unimplemented script, do not invent its output: state that the step is unavailable, apply the method qualitatively, and report only numbers the user supplied or that an implemented script produced.

**Implementation status (v0.1.0).** Implemented and tested: `action_contract_check.py`. Not yet implemented: `chart_lint.py`, `number_trace.py`, `render_chart.py`, `render_numbers.py`. Where a named script is not yet implemented, do not invent its output: say that the step is unavailable, state the method from this file, and report only numbers the user supplied or that an implemented script produced.

**Job.** Communication that leads to a decision. Pairs perceptual chart selection with structured executive narrative.

**Method.**
1. **Inputs:** one or more result envelopes or user-provided tables. If the user asks for new analysis, hand off.
2. **Headline:** one sentence stating finding + implication + decision (author-driven mode).
3. **Structure:** situation → finding → decision needed → options → recommendation → If-Then actions. ≤ 1 page or ≤ 3 slides by default (X).
4. **Chart choice** with the `chart_chooser` rules below:
   - comparisons of magnitude: position on a common scale (dot plot or bar from zero);
   - a difference between two series: plot the difference directly;
   - part-to-whole with ≤ 5 parts: pie or stacked bar acceptable;
   - forecast: a fan or interval chart, never a lone point;
   - one accent colour on the decision-relevant element.
5. **Render** with `render_chart.py`: matplotlib PNG if available, else Vega-Lite JSON. Titles are declarative sentences.
6. **Number trace:** every numeral in the brief must match a numeric leaf of an input envelope or a number the user stated (automated `number_trace.py` enforcement is planned for v0.2). Untraced or model-derived numbers are not permitted.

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

Full specification, worked tests and rationale: `references/spec.md`. Shared rules: `references/shared/`.
