# Proposal

## Why

DR-0043 moved the test ceiling to 125,000 line-equivalents and named when to look again: the
record left its cleanup open and said the next review starts from its readings. On 2026-12-16 the
source-budget measure reads 121,710 of 125,000 at `d4adff34a`, the head of `dev`, with 3,290 free.

The lane `lane-write-lease-holder` reads 125,477 at `bb8909077`: its tests add 3,767, and the lane
is 477 over the ceiling. It is ready to land otherwise: its full precheck passed on that tree
(10,588 tests, one skipped, no finding), its model review chain covers it from `candidate/dev`, and
its Changes are archived except `repeated-test-helper-repair`, whose commit `de24f1845` already
lies inside the measured tree. Its proof stopped on the ceiling alone. The lane
`release-age-readers`, set for 0.2.0-beta.16, landed on 2026-12-14 (`727845e74`); its tests already
lie inside the 121,710 reading at `dev`.

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication and
superseded mechanics. The owner asked on 2026-11-26 for redundant code and parallel implementations
to be removed before any step, allowing one only where removal cannot make the room, and delegated
on 2026-11-25 that a measured batch which does not fit takes that order without coming back to
him.

## What Changes

- The test ceiling in `.config/checks/format-selection/policy.toml` moves one step, from 125,000
  to 130,000 line-equivalents.
- DR-0045 records the review DR-0043 left open: what was read for removal, what needs the space,
  why removal does not make the room, and when to look again. It updates DR-0043, which carries
  the mark in its front matter and at its step and its revisit point.
- The decision index gains DR-0045's row and the mark on DR-0043's row.

Not breaking: the number is this repository's own declaration, and no governed repository reads it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The native source-budget declaration owns the number, so `skip_specs: true` applies.

## Impact

`.config/checks/format-selection/policy.toml`, `docs/decisions/dr-0045-test-budget-step-130.md`,
`docs/decisions/dr-0043-test-budget-step-125.md`, `docs/decisions/README.md`, and this Change. The
Change stands alone and lands before the lanes it gives room to, for the reason that DR-0028 gives
against a step inside a row. The product and tools ceilings do not move.
