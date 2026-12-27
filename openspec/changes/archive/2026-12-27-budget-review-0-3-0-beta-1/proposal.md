# Proposal

## Why

DR-0047 set the next review at whichever comes first: the product reaches 93,000 line-equivalents,
0.2.0 is tagged, or the 0.3.0 reduction lands. DR-0054 answered the 0.2.0 tag and left the
recheck point at 93,000 for the product. On 2026-12-24 the source-budget gate reads, at `dev`
`03961ef13`, enforced product 91,762 of 95,000, tests 128,902 of 130,000, tools 8,834 of 10,000,
with `source_budget_recheck_due:version:0.3.0-beta.1!=0.2.0` in `advisory_gaps`. At the head
`61334b8da` of the lane `history-rebuild-apply`, queued to land before the 0.3.0-beta.1 tag, it
reads product 93,980 (1,020 free), tests 129,607 (393 free), tools 8,831 (1,169 free), with the
product recheck point reached. The review is due.

## What Changes

- `docs/decisions/dr-0056-budget-review-0-3-0.md`: a new decision record that makes that review:
  the ceilings kept at 95,000 product, 130,000 tests and 10,000 tools; the reviewed version
  moved to 0.3.0-beta.1; the recheck points moved to 94,500 for the product and 129,900 for the
  tests; and the tests' 393 remaining room at the landing head named, with no step taken and T-22
  standing. It updates DR-0047 and DR-0054.
- `.config/checks/format-selection/policy.toml`: `[source_budget] recheck` becomes
  `{ python_product = 94500, python_tests = 129900 }` and `reviewed_version` becomes
  `"0.3.0-beta.1"`.
- DR-0047 and DR-0054 gain `updated_by: DR-0056` with their marks; `docs/decisions/README.md`
  gains DR-0056's row and names DR-0054 and DR-0056 as updating DR-0047.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes: the declaration's values change, and the behavior the requirement
of DR-0050 describes stays the same.

## Impact

Two declaration values in the source-budget policy, one decision record, the register rows and
the update marks. No code, no test, no gate, no verdict and no limit.
