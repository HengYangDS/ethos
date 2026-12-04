---
subject: ethos:decision:test-budget-step-120
role: decision
state: canonical
decision_id: DR-0040
decision_status: accepted
date: 2026-12-03
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates: DR-0033
---

# DR-0040: The Test Ceiling Moves to 120,000 for the Lanes and Rows That Wait

Purpose: preserve the review that DR-0033's revisit point required, what was removed first, why the
test ceiling moved one more 5,000 step, and when to look again.

See also: [DR-0010: Source-budget non-compensation](dr-0010-source-budget-non-compensation.md),
[DR-0019: The source budget counts code, not layout](dr-0019-layout-invariant-source-budget.md),
[DR-0033: The test ceiling moves to 115,000 for the built slices that wait](dr-0033-test-budget-step-115.md),
whose step and whose revisit point this record replaces, and the `test-budget-step-120` OpenSpec
Change.

## Context

DR-0033 asked for a review when the tests reach 113,000 line-equivalents. On 2026-12-04 the
source-budget measure reads 114,388 of 115,000 at `6b5482cfe` (dev), and 612 are free. Two lanes
wait to land, each measured on its own head the same day: `rehearsal-admission` reads 114,956, 44
free, and `peer-accepted-history` adds 317 over its base of 113,850. Their additions together are
885 against 612 free. The `ethos forge` lane opens on 2026-12-04 and measures its tests when they
are built. The rows proposed for the 12-12 batch, stacked with the three waiting lane diffs on
2026-12-01, read 115,227, 227 over the ceiling.

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication and
superseded mechanics. The owner's rule of 2026-11-26 asked for that removal first, and it landed:
the cleanup patch `ec70b6696` of 2026-11-27 removed redundant code and parallel implementations
from 99 files of product and tests, and it ships with 0.2.0-beta.13. The owner decided on
2026-12-03 that the ceiling takes this step, to 120,000, and that the lane opens on 2026-12-04.

## Decision

- **Removed first.** The beta.13 cleanup patch removed redundant code and parallel
  implementations in product and tests (99 files, landed as `ec70b6696` on 2026-11-28 by the
  owner's decision D-41). A second scouting sweep on 2026-12-03 at `1018883ab` measured what the
  mechanical forms still find: four same-shape test groups (about 32 lines) and ten repeated
  statement runs worth a helper (about 94 lines, an upper bound). Its judgement part — tests that
  assert one behaviour twice, and superseded paths, about 216 lines — is unproved, and its review
  is planned after the tag.
- **What still needs the space.** The two waiting lane heads measured on 2026-12-04 add 885 test
  line-equivalents together against 612 free: `rehearsal-admission` 568 at its own head (114,956
  of 115,000) and `peer-accepted-history` 317 over its base. The forge lane's tests and the
  12-12 rows come on top; the stacked reading of 2026-12-01 put the three proposed rows with the
  three waiting lane diffs at 115,227.
- **Why not more removal now.** The mechanical forms have returned about 126 unproved lines, and
  the judgement review is not run: it needs the whole suite's coverage and one behaviour at a
  time, and it is planned after the tag. Even the full unproved 216 lines would not cover the 885
  that the two measured lane heads owe.
- **The step.** The test ceiling moves one step, from 115,000 to 120,000 line-equivalents.

## Alternatives Rejected

- **Hold the two lanes for a later batch:** `rehearsal-admission` lands the release-rehearsal
  reading that the 0.2.0-beta.13 tag probe reads, and `peer-accepted-history` is set for 12-12;
  each batch holds its own rows.
- **Read coverage by test before the step:** it needs one run of the whole suite under the host
  queue and then a removal one behaviour at a time, while the lanes wait. It stays the input of
  the next review.
- **Compress or relabel tests:** invalid repairs under the product design contract and DR-0019.
- **Two steps at once:** DR-0010 allows one reviewed step at a time.
- **Take the step inside the rehearsal lane:** it would put the budget decision in one lane and
  leave the others without space, as DR-0028 found with a row.

## Consequences and Boundary

- The tests have 5,612 line-equivalents of space against 885 measured by the two waiting lane
  heads.
- This record admits no growth by itself. Each later step needs its own review and a measured
  removal.
- Of DR-0033, this record replaces the step and the revisit point. Its review, its rejected
  alternatives and its other consequences stand as written.

## Evidence and Revisit

The repository's owner decided the step on 2026-12-03, on the measured proposal of the session
that builds the product; that session re-read the three ceilings and the two lane heads on
2026-12-04. Measurements: the source-budget reading at `6b5482cfe`, the two lane heads'
readings, the stacked reading of 2026-12-01 (`stack-1212-with-lanes-20261201.out`), and the
scouting sweep (`beta-13/drafts/test-sweep-2/`). Revisit when the tests reach 118,000, when the
next beta after 0.2.0-beta.13 is tagged, or when the 0.3.0 reduction lands, whichever comes
first. That review reads coverage by test.
