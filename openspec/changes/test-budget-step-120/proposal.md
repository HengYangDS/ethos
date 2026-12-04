# Proposal

## Why

DR-0033 moved the test ceiling to 115,000 line-equivalents and named its own revisit: when the
tests reach 113,000. On 2026-12-04 the source-budget measure reads 114,388 of 115,000 at
`6b5482cfe` (dev), and 612 are free.

The room that is owed is larger than that. Two lanes wait to land, each measured on its own head
on 2026-12-04: `rehearsal-admission` reads 114,956, 44 free, and `peer-accepted-history` adds 317
over its base. Their additions together are 885 against 612 free. The `ethos forge` lane opens on
2026-12-04 and measures its tests when they are built. The rows proposed for the 12-12 batch,
stacked with the three waiting lane diffs on 2026-12-01, read 115,227, 227 over the ceiling.

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication, and the
owner's rule of 2026-11-26 asked for the removal first. That removal landed: the cleanup patch of
2026-11-27 (`ec70b6696`, 99 files) removed redundant code and parallel implementations from
product and tests, and it ships with 0.2.0-beta.13. A second scouting sweep on 2026-12-03
(`1018883ab`) measured four same-shape test groups (about 32 lines) and ten repeated statement
runs (about 94 lines, an upper bound); its judgement part (about 216 lines) is unproved and
planned after the tag. The owner decided on 2026-12-03 that the ceiling takes one step, to
120,000, and that this lane opens on 2026-12-04.

## What Changes

- The test ceiling in `.config/checks/format-selection/policy.toml` moves one step, from 115,000
  to 120,000 line-equivalents.
- DR-0040 records the review: what was removed first, what needs the space, why further removal
  does not close the gap now, and when to look again. It is written in the form of
  `decision-record-form`, it updates DR-0033, and DR-0033 carries the two marks.

Not breaking: the number is this repository's own declaration, and no governed repository reads
it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The native source-budget declaration owns the number, so `skip_specs: true` applies.

## Impact

`.config/checks/format-selection/policy.toml`, `docs/decisions/dr-0040-test-budget-step-120.md`,
`docs/decisions/dr-0033-test-budget-step-115.md`, `docs/decisions/README.md`, and this Change. The
Change stands alone and before the lanes it gives room to, for the reason that DR-0028 gives
against a step inside a row.
