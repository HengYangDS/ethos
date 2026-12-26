# Proposal

## Why

DR-0056 left the next review at whichever comes first: the product reaches 94,500, the tests
reach 133,000, or the 0.3.0 reduction lands. On 2026-12-27 the source-budget gate reads, at
`dev` `d9f3e581e`, enforced product 94,539 of 95,000 (461 free), tests 130,521 of 135,000
(4,479 free), tools 8,831 of 10,000 (1,169 free), with
`source_budget_recheck_due:python_product:94539>=94500` in `advisory_gaps`. The review is due.

## What Changes

- `docs/decisions/dr-0058-budget-recheck-0-3-0-beta-1-product.md`: a new decision record that
  makes that review: the ceilings kept at 95,000 product, 135,000 tests and 10,000 tools; the
  reviewed version kept at 0.3.0-beta.1; the product recheck point moved to 94,750; and the
  room the quality Changes have named, with no step taken. It updates DR-0047 and DR-0056.
- `.config/checks/format-selection/policy.toml`: `[source_budget] recheck` becomes
  `{ python_product = 94750, python_tests = 133000 }`.
- DR-0047 and DR-0056 gain `updated_by: DR-0058` with their marks; `docs/decisions/README.md`
  gains DR-0058's row and names DR-0058 as updating DR-0047 and DR-0056.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes: the declaration's value changes, and the behavior the requirement
of DR-0050 describes stays the same.

## Impact

One declaration value in the source-budget policy, one decision record, the register rows and
the update marks. No code, no test, no gate, no verdict and no limit.
