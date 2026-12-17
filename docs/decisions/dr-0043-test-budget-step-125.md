---
subject: ethos:decision:test-budget-step-125
role: decision
state: canonical
decision_id: DR-0043
decision_status: superseded
date: 2026-12-13
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates: DR-0039
  updated_by: DR-0045
  superseded_by: DR-0045
---

# DR-0043: The Test Ceiling Moves to 125,000 Because Removal Cannot Make the Room

> Superseded by [DR-0045](dr-0045-test-budget-step-130.md) on 2026-12-16. This record no longer
> governs.

Purpose: preserve the review that DR-0039's revisit point required, what was removed or read for
removal first, why the test ceiling moved one more 5,000 step, and when to look again.

See also: [DR-0010: Source-budget non-compensation](dr-0010-source-budget-non-compensation.md),
[DR-0019: The source budget counts code, not layout](dr-0019-layout-invariant-source-budget.md),
[DR-0039: The test ceiling moves to 120,000 for the lanes and rows that
wait](dr-0039-test-budget-step-120.md), whose step and whose revisit point this record replaces,
and the `test-budget-step-125` OpenSpec Change.

## Context

DR-0039 asked for a review when the tests reach 118,000, when the next beta after 0.2.0-beta.13 is
tagged, or when the 0.3.0 reduction lands. The first two have happened: 0.2.0-beta.14 and
0.2.0-beta.15 are tagged, and on 2026-12-13 the source-budget measure read 119,225 of 120,000 at
`9eab17bf2`, the head of `dev`, with 775 free.

The same day the lane `lane-write-lease-holder`, which makes a lane write admit only the Lease
holder's own process lineage, read 120,772 at `2721e65c2`, and its readiness refused it on the
ceiling: its tests add 1,547. The lane `stat-cache-fixture` read 119,237 at `ab4d33c86`, 12 more.
The lane `release-age-readers`, set for 0.2.0-beta.16, started from `dev` that day with no tests
yet.

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication and
superseded mechanics. The owner's rule of 2026-11-01 asks for that removal first, and on
2026-11-26 the owner asked for redundant code and parallel implementations to be removed before
any step, allowing one only where removal cannot make the room. The owner delegated on 2026-11-25
that a measured batch which does not fit takes that order, cut first and then one step, without
coming back to the owner.

## Decision

- **The growing owner's own redundancy.** An independent read-only reading of the tests that
  `lane-write-lease-holder` adds found eleven redundancies rated likely or better, about 242
  effective lines: repeated bindings and requests that a shared helper or fixture holds, three
  groups of one shape that become parametrized tests, and assertions that another test of the same
  input already makes. Seven more, about 45 lines, were rated possible. The lane cuts what its
  tests prove redundant before it lands. It found no block of tests left for the mechanism the lane
  replaced: each case of the old comparison was changed in place to the new refusal and still
  guards its own command.
- **The rest of the suite.** A scan of every module under `tests` at `2721e65c2` found four test
  groups of one shape within a file, about 20 lines, and no helper repeated across files. The
  coverage reading of 2026-11-25 and the scouting sweep of 2026-12-03, which DR-0039 named as the
  start of this review, were not read again; their unproved lines are counted whole below.
- **Why removal does not make the room.** Counted whole, every candidate returns less than the
  need. With all 287 lines of the lane's reading removed its tests are still about 1,260 over
  `dev`, and `stat-cache-fixture` adds 12; the sweep's 342 lines and the scan's 20 added to the 775
  free give 1,137. The lane would still not fit, and `release-age-readers` comes on top.
- **The step.** The test ceiling moves one step, from 120,000 to 125,000 line-equivalents.
  (Replaced by [DR-0045](dr-0045-test-budget-step-130.md).)

## Alternatives Rejected

- **Hold `lane-write-lease-holder` until a cleanup of the whole suite makes the room:** the
  candidates above return less than the need, and the cleanup that the owner asked for on
  2026-11-26 has no lane of its own yet. The lane's fix to write admission would wait on work
  whose yield the readings do not support.
- **Take the step inside `lane-write-lease-holder`:** it would put the budget decision in a Change
  about lane write admission and leave the other lanes to wait for it, as DR-0028 found with a row.
- **Compress or relabel tests:** invalid repairs under the product design contract and DR-0019.
- **Two steps at once:** DR-0010 allows one reviewed step at a time.

## Consequences and Boundary

- The ceiling leaves 5,775 free at `dev` on 2026-12-13 against 1,559 measured, before the lane's
  cut.
- The step makes room without making the suite smaller. The cleanup that the owner asked for on
  2026-11-26 stays open; the next review starts from the readings in this record.
- This record admits no growth by itself. Each later step needs its own review and a measured
  removal.
- Of DR-0039, this record replaces the step and the revisit point. Its review, its rejected
  alternatives and its other consequences stand as written.

## Evidence and Revisit

The session that builds the product decided the step on 2026-12-13 under the owner's delegation of
2026-11-25 and the order of 2026-11-26. Measurements: the source-budget readings of 2026-12-13 at
`9eab17bf2`, `2721e65c2` and `ab4d33c86`; the reading of the lane's added tests; and the scan of
the suite at `2721e65c2`. The design of the `test-budget-step-125` Change states each figure.
Revisit when the tests reach 123,000, when 0.2.0 is tagged, or when the 0.3.0 reduction lands,
whichever comes first. That review starts from the readings above and from the cleanup's own
results. (Replaced by [DR-0045](dr-0045-test-budget-step-130.md).)
