# Proposal

## Why

DR-0047 set the product budget's next review at whichever comes first: the product reaches
93,000 line-equivalents, 0.2.0 is tagged, or the 0.3.0 reduction lands. `v0.2.0` was tagged on
2026-12-23 at `4521849e0`, and the source-budget report at that head lists
`source_budget_recheck_due:version:0.2.0!=0.2.0-beta.17` in `advisory_gaps` (DR-0050). The
review is due: the readings must be read and the reviewed version brought to 0.2.0.

## What Changes

- `docs/decisions/dr-0054-budget-review-0-2-0.md`: a new decision record that makes the 0.2.0
  review DR-0047 asks for: the readings at `4521849e0`, the ceilings kept at 95,000 product,
  130,000 tests and 10,000 tools, the recheck point kept at 93,000, and the reviewed version
  moved to 0.2.0. It updates DR-0047.
- `.config/checks/format-selection/policy.toml`: `[source_budget] reviewed_version` becomes
  `"0.2.0"`, so the report no longer lists the version line until the next tracked `VERSION`
  bump.
- DR-0047 gains `updated_by: DR-0054` and one mark; `docs/decisions/README.md` gains DR-0054's
  row.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes: the declaration's value changes, and the behavior the requirement
of DR-0050 describes stays the same.

## Impact

One declaration value in the source-budget policy, one decision record, the register row and
DR-0047's update mark. No code, no test, no gate, no verdict and no limit.
