# Proposal

## Why

G-20 (owner 2026-12-25) and 统筹规划's decision of 2026-12-28: `quality-gate-tightening` 2.2
(A2–A8, estimated product 1,020 line-equivalents) lands in full scope, with no scope cut. At
`dev` `80df1fc9c` the source-budget gate reads: verdict pass, state clean, no required gaps;
enforced product 94,580 of 95,000 (420 free), tests 130,677 of 135,000 (4,323 free), tools
8,831 of 10,000 (1,169 free); `advisory_gaps` []. DR-0010 allows one 5,000 step only after the
growing owner retires proved duplication and superseded mechanics; a read-only scan of
`src/ethos` found no removable accidental complexity: no top-level definition named nowhere
else and no two function bodies of three or more statements identical. The room (420) does not
cover the need (1,020), so the product ceiling moves one step to 100,000 (DR-0060).

## What Changes

- `docs/decisions/dr-0060-product-budget-step-100.md`: a new decision record that makes that
  review: the product ceiling moves 95,000 → 100,000; the product recheck point moves 94,750 →
  97,300 (2,700 free, about half the 5,420 free after the step); the tests ceiling 135,000 and
  point 133,000 and the tools ceiling 10,000 stay; `reviewed_version` stays 0.3.0-beta.3.
- `.config/checks/format-selection/policy.toml`: `[source_budget] terminal.python_product`
  becomes 100000 and `recheck.python_product` becomes 97300.
- DR-0047 and DR-0059 gain `updated_by: DR-0060`; `docs/decisions/README.md` gains DR-0060's
  row and names DR-0060 as updating DR-0047 and DR-0059.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes: the declaration's values change, and the behavior DR-0050's
requirement describes stays the same.

## Impact

Two declaration values in the source-budget policy, one decision record, the register rows and
two update marks. No code, no test, no gate, no verdict and no refusal.
