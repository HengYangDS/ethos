# Proposal

## Why

DR-0039 moved the test ceiling to 120,000 line-equivalents and named its revisit: when the tests
reach 118,000, when the next beta after 0.2.0-beta.13 is tagged, or when the 0.3.0 reduction lands.
The first two have happened. On 2026-12-13 the source-budget measure read 119,225 of 120,000 at
`9eab17bf2`, the head of `dev`, with 775 free.

The work that waits needs more than that. The lane `lane-write-lease-holder`, which makes a lane
write admit only the Lease holder's own process lineage, read 120,772 at `2721e65c2`: its tests add
1,547 and the lane is 772 over. An independent reading of its added tests found at most about 287
effective lines of redundancy; the lane cuts what proves redundant before it lands, and even if all
of it goes, the remainder of about 1,260 is over the 775 free. The lane `stat-cache-fixture` adds
12, and the lane `release-age-readers`, set for 0.2.0-beta.16, adds tests that are not measured
yet.

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication, and the
owner asked on 2026-11-26 for redundant code and parallel implementations to be removed before any
step, allowing one only where removal cannot make the room. A scan of the whole suite on
2026-12-13 found four test groups of the same shape, about 20 lines, and no duplicated helper.

## What Changes

- The test ceiling in `.config/checks/format-selection/policy.toml` moves one step, from 120,000
  to 125,000 line-equivalents.
- DR-0043 records the review that DR-0039's revisit asked for: what was removed first, what needs
  the space, why removal does not make the room, and when to look again. It updates DR-0039,
  which carries the mark in its front matter and on its step and its revisit point.
- The decision index gains DR-0043's row and the mark on DR-0039's row.

Not breaking: the number is this repository's own declaration, and no governed repository reads
it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The native source-budget declaration owns the number, so `skip_specs: true` applies.

## Impact

`.config/checks/format-selection/policy.toml`, `docs/decisions/dr-0043-test-budget-step-125.md`,
`docs/decisions/dr-0039-test-budget-step-120.md`, `docs/decisions/README.md`, and this Change. The
Change stands alone and lands before the lanes it gives room to, for the reason that DR-0028 gives
against a step inside a row. The product and tools ceilings do not move.
