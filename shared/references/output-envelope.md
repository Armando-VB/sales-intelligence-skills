# Result envelope (how skills hand results to each other)

```json
{ "skill": "sales-intelligence-forecast-accuracy-audit", "version": "1.0.0", "generated_at": "ISO-8601",
  "scope": {"period": "FY26-Q2", "scope_id": "na-enterprise"},
  "results": { "...skill-specific, documented in the skill's references/output-schema.md" },
  "actions": [ {"if": "...", "then": "...", "owner": "...", "by": "...", "check": "..."} ],
  "evidence": [ {"rule": "...", "source_key": "fildes2009", "grade": "B", "domain": "O", "local": "6/6 over, p=0.031"} ],
  "assumptions": [], "warnings": [] }
```

A skill **may consume** another skill's envelope as an optional input. Examples: sales-intelligence-forecast-call reads `calibration` from sales-intelligence-forecast-accuracy-audit, and sales-intelligence-executive-sales-brief reads any envelope. A skill **never requires** another skill to be installed.
