# Proposal

## Why

DR-0036 moved the product ceiling to 90,000 line-equivalents and named when to look again:
revisit when the product reaches 88,000 before the 0.3.0 reductions. On 2026-12-17 the
source-budget measure reads 89,833 of 90,000 at `4f99bfbfb`, the head of `dev`, with 167 free.

The lane `docs-paradigm-terminal` reads 90,051 at `1a5f4abd4`: its product code adds 218
line-equivalents, and the lane is 51 over the ceiling. It is ready to land otherwise: its full
precheck passed on that tree (9,349 passed, one skipped, no finding), its model review chain covers
it from `candidate/dev`, and its Change is archived at that head. Its proof stopped on the ceiling
alone.

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication and
superseded mechanics. The owner asked on 2026-11-26 for redundant code and parallel implementations
to be removed before any step, allowing one only where removal cannot make the room, and delegated
on 2026-11-25 that a measured batch which does not fit takes that order without coming back to
him.

## What Changes

- The product ceiling in `.config/checks/format-selection/policy.toml` moves one step, from 90,000
  to 95,000 line-equivalents.
- DR-0047 records the review DR-0036 asked for: what was read for removal, what needs the space,
  why removal does not make the room, and when to look again. It supersedes DR-0036, which carries
  the mark in its front matter and at its step and its revisit point.
- The decision index gains DR-0047's row and the mark on DR-0036's row.

Not breaking: the number is this repository's own declaration, and no governed repository reads it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The native source-budget declaration owns the number, so `skip_specs: true` applies.

## Impact

`.config/checks/format-selection/policy.toml`, `docs/decisions/dr-0047-product-budget-step-95.md`,
`docs/decisions/dr-0036-product-budget-step-90.md`, `docs/decisions/README.md`, `CHANGELOG.md`,
and this Change. The Change stands alone and lands before the lane it gives room to, for the reason
that DR-0028 gives against a step inside a row. The test and tools ceilings do not move.
