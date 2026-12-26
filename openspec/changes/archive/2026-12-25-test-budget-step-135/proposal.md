# Proposal

## Why

DR-0045 moved the test ceiling to 130,000 line-equivalents and named when to look again: when
the tests reach 128,000, when 0.2.0 is tagged, or when the 0.3.0 reduction lands. DR-0054
answered the 0.2.0 tag at `4521849e0` with 1,887 free; since then the tests grew to 129,824 at
`dev` `d9004796f` on 2026-12-25, with 176 free.

The lane `lane-operations` reads 130,248 at `4cb43cdf6`: its tests add 3,092 tokens, 424
line-equivalents, and the lane is 248 over the ceiling. It is ready to land otherwise: its
incremental precheck passed on its archived tree (drlo-pc13-arc, 55 of 580 test files, 678
passed, 0 findings), its model review chain covers it from `d9004796f` to `c7c9316a8`, and its
Change is archived. Its full proof stopped on the ceiling alone (`drlo`, 2026-12-26 00:11:49,
verdict block gapped, root cause source-budget; the six gates that failed after it are
`gate_dependency_not_proven` downstream of it).

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication and
superseded mechanics. The owner asked on 2026-11-26 for redundant code and parallel
implementations to be removed before any step, allowing one only where removal cannot make the
room, and delegated on 2026-11-25 that a measured batch which does not fit takes that order
without coming back to him.

## What Changes

- The test ceiling in `.config/checks/format-selection/policy.toml` moves one step, from 130,000
  to 135,000 line-equivalents.
- DR-0057 records the review: the readings at `dev` and at the lane head, the fresh read-only
  reading of the lane's added tests, why removal does not make the room, and when to look again.
  It updates DR-0045, which carries the mark in its front matter and at its step and its revisit
  point.
- The decision index gains DR-0057's row and the mark on DR-0045's row.

Not breaking: the number is this repository's own declaration, and no governed repository reads it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The native source-budget declaration owns the number, so `skip_specs: true` applies.

## Impact

`.config/checks/format-selection/policy.toml`, `docs/decisions/dr-0057-test-budget-step-135.md`,
`docs/decisions/dr-0045-test-budget-step-130.md`, `docs/decisions/README.md`, and this Change. The
Change stands alone in its own lane and lands before the lane it gives room to, for the reason
that DR-0028 gives against a step inside a row. The product and tools ceilings do not move.
