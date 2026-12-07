# Bibliography and evidence grades

`bibliography.yaml` lists 70 sources with a grade (A, B, C, D, M, X) and a domain tag
(S sales, O other organisational, L laboratory). The ladder, the wording each grade
allows, and the descriptive vs prescriptive cap are in `shared/references/evidence-ladder.md`.

**Verification status.** `audit_status` is one of:

- `verified`: checked against its source record.
- `corrected`: an earlier draft claim was corrected; the verified form is used.
- `added`: a well-established source added during repository authoring, **not yet checked against its DOI or publisher record**. 24 entries are in this state. Treat them as unverified until `checked_on` is set.

The grade is currently stored as assigned. Computing it automatically from
`peer_reviewed` / `design` / `causal_design` / `replications` fields (and failing CI on mismatch)
is specified in `shared/references/evidence-ladder.md` but **not implemented yet**.
