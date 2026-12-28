# Proposal

## Why

On 2026-12-28 the source-budget gate reads at `dev` `ecb37f203`: verdict pass, state clean, no
required gaps; enforced product 94,580 of 95,000 (420 free), tests 130,677 of 135,000 (4,323
free), tools 8,831 of 10,000 (1,169 free); `VERSION` is `0.3.0-beta.3` and `advisory_gaps`
holds `source_budget_recheck_due:version:0.3.0-beta.3!=0.3.0-beta.1`. DR-0050 keeps the version
line due from the next `VERSION` bump until a review updates `reviewed_version`, so the G-20
budget recheck is due. Neither coordinate recheck point is reached (product 94,580 < 94,750,
tests 130,677 < 133,000).

## What Changes

- `docs/decisions/dr-0059-budget-recheck-0-3-0-beta-3.md`: a new decision record that makes that
  review: the ceilings stay at 95,000 product, 135,000 tests and 10,000 tools; the recheck
  points stay at 94,750 product and 133,000 tests; `reviewed_version` moves to 0.3.0-beta.3; and
  the room the G-20 quality Changes have is recorded. It updates DR-0058.
- `.config/checks/format-selection/policy.toml`: `[source_budget] reviewed_version` becomes
  `"0.3.0-beta.3"`.
- DR-0058 gains `updated_by: DR-0059`; `docs/decisions/README.md` gains DR-0059's row and names
  DR-0059 as updating DR-0058.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes: the declaration's value changes, and the behavior DR-0050's
requirement describes stays the same.

## Impact

One declaration value in the source-budget policy, one decision record, the register rows and
one update mark. No code, no test, no gate, no verdict and no limit.
