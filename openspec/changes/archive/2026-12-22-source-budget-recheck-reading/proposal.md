# Proposal

## Why

DR-0047 names when the product ceiling must be reviewed again: when the product reaches 93,000
line-equivalents, when 0.2.0 is tagged, or when the 0.3.0 reduction lands, whichever comes first.
That point lives only in the decision record's prose, so a person has to remember it. The 12-17
retrospective recorded the cost as F-1: the 90,000 ceiling stopped a ready lane whose reading was
89,833 of 90,000 with 167 free, and no reading said the review point had passed.

At `1d9326c15` on 2026-12-21 the reading is 90,695 of 95,000 for the product, 127,576 for the
tests and 8,828 for the tools; `VERSION` is `0.2.0-beta.17`. This Change gives the recheck point
to the source-budget reading's own declaration and report, so the report itself says when the
review is due. It adds no gate and changes no verdict (DR-0035: a rule that enters in the
reporting state and changes no verdict is not a new rule of the freeze). It also closes the
cleanup line DR-0047 left open, now that the T-22 cleanup landed as `1d9326c15`.

## What Changes

- `.config/checks/format-selection/policy.toml` `[source_budget]` declares the recheck point
  `recheck = { python_product = 93000 }` and the product version the budget was last reviewed at,
  `reviewed_version = "0.2.0-beta.17"`.
- `src/ethos/repository/policy/quality/source_budget.py`: `Policy` reads both declarations and
  validates them with the limits: a recheck coordinate is a declared terminal coordinate with a
  positive value at or below its ceiling, and `reviewed_version` is a canonical SemVer version.
- `src/ethos/domain/source_budget/measurement.py`: `source_budget_report` lists in its existing
  `advisory_gaps` one line for each recheck coordinate whose enforced value has reached its point
  (`source_budget_recheck_due:<name>:<enforced>>=<point>`), and one when the tracked `VERSION`
  differs from `reviewed_version` (`source_budget_recheck_due:version:<version>!=<reviewed>`). A
  `VERSION` that cannot be read adds `source_budget_recheck_version_unreadable`. The verdict,
  `required_gaps`, `terminal` and the gate runner's reading stay unchanged: the gate runner does
  not read `advisory_gaps`.
- `docs/decisions/dr-0050-budget-recheck-read-by-the-report.md`: a new record that updates DR-0047,
  closes the cleanup line with the `redundancy-cleanup` result and records that the revisit point
  is read by the source-budget report. DR-0047 gains `updated_by: DR-0050` and its two update
  marks, and `docs/decisions/README.md` gains DR-0050's row.
- `openspec/specs/quality` delta: one added requirement for the recheck advisory.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`quality`: a new requirement, `Source-budget recheck advisory`, states that the declaration owns
the recheck point and the reviewed version and that the report lists due rechecks in
`advisory_gaps` without changing its verdict.

## Impact

- `.config/checks/format-selection/policy.toml`,
  `src/ethos/repository/policy/quality/source_budget.py`,
  `src/ethos/domain/source_budget/measurement.py`,
  `docs/decisions/dr-0050-budget-recheck-read-by-the-report.md`,
  `docs/decisions/dr-0047-product-budget-step-95.md`, `docs/decisions/README.md`, the quality spec
  delta, the source-budget tests and this Change.
- No gate, refusal, verdict or limit changes. The recheck advisory appears in the source-budget
  gate report and in `source_budget_report`; nothing yet reads `advisory_gaps` as a failure.
- Out of scope: `RetirementOperation.tree` (item 9), which changes the persisted schema and waits
  for the 0.2.0 tag; and the other items of the 12-19 plan.
