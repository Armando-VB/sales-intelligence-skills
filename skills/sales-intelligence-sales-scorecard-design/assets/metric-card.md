# Metric Definition Card Template

Complete one card per metric. Every metric must map to at least one recurring decision and (if rewarded or tracked as a target) carry a paired counter-metric. Keep <= 7 metrics per role view.

| Field | Specification |
|---|---|
| **Metric Name** | `<clear, unambiguous name>` |
| **Role View(s)** | `<e.g., Rep / Frontline Manager / VP Sales / RevOps>` (single view cap: <= 7 metrics) |
| **Decision Served** | `<exact recurring decision this metric informs>` |
| **Indicator Type** | `Lagging` \| `Leading` \| `Counter-metric` |
| **Hypothesised Mechanism** | *(Required for leading indicators)* `<why this leading metric should move the lagging outcome>` |
| **Paired Counter-Metric** | *(Required if tracked/rewarded)* `<metric that exposes gaming of this indicator>` |
| **Formula** | `<numerator / denominator or aggregation rule>` |
| **Canonical Source Fields** | `<fields from references/shared/data-dictionary.md>` |
| **Grain & Filters** | `<entity grain, opp_type separation, exclusions>` |
| **Owner** | `<exactly one role or name>` |
| **Review Cadence** | `daily` \| `weekly` \| `monthly` \| `quarterly` |
| **Action Threshold (If)** | `<observable cue + threshold>` |
| **Triggered Action (Then)** | `<specific action + check>` |
| **Evidence Status** | `tested` \| `observed association` \| `hypothesis` (plus `grade·domain`) |
