# Proposal

## Why

DR-0033 moved the test ceiling to 115,000 line-equivalents and named its own revisit: when the
tests reach 113,000, with a review that reads coverage by test. The tests had passed that point by
2026-11-24, and the review was made on 2026-11-25. On 2026-12-04 the source-budget measure read
114,388 of 115,000 at `6b5482cfe`, then the head of `dev`, with 612 free.

The work that waits needs more than that. Measured against the same reading, the head of the lane
`rehearsal-admission` read 114,956 on 2026-12-04, 568 over it. Stacked on `1018883ab` on
2026-12-03, the three rows proposed for the 12-12 batch read 115,329, 941 over, and with the lane
`peer-accepted-history` on top 115,647, 318 more. Together that is 1,827 against 612 free. A lane
for the forge commands was planned for 2026-12-04 and was not open on 2026-12-05; its tests are not
counted.

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication, and the
owner's rule of 2026-11-01 asks for that removal first. On 2026-11-26 the owner asked for the
redundant code and the parallel implementations to be removed before any step. That removal
landed on 2026-11-28: the cleanup `ec70b6696` (93 files) took the tests from 114,708 to 114,308.
A scouting sweep on 2026-12-03 at `1018883ab` found about 126 more lines by the mechanical forms
and estimated about 216 by judgment, none proved safe to cut. The owner decided on 2026-12-03
that the ceiling takes one step, to 120,000, in a lane opened on 2026-12-04.

The lane was refreshed on 2026-12-05 onto `dev` at `5e1958eed`, where the tests read 114,218.

## What Changes

- The test ceiling in `.config/checks/format-selection/policy.toml` moves one step, from 115,000
  to 120,000 line-equivalents.
- DR-0039 records the review: the review that DR-0033 asked for, what was removed first, what
  needs the space, why further removal does not close the gap now, and when to look again. It
  follows the decision-record form of the Docs Registry and updates DR-0033, which carries the
  mark in its front matter and one mark each on its step and its revisit point.
- The decision index gains DR-0039's row and the mark on DR-0033's row.

Not breaking: the number is this repository's own declaration, and no governed repository reads
it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The native source-budget declaration owns the number, so `skip_specs: true` applies.

## Impact

`.config/checks/format-selection/policy.toml`, `docs/decisions/dr-0039-test-budget-step-120.md`,
`docs/decisions/dr-0033-test-budget-step-115.md`, `docs/decisions/README.md`, and this Change. The
Change stands alone and before the lanes it gives room to, for the reason that DR-0028 gives
against a step inside a row.
