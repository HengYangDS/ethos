---
subject: ethos:decision:test-budget-step-130
role: decision
state: canonical
decision_id: DR-0045
decision_status: accepted
date: 2026-12-16
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates: DR-0043
  updated_by: DR-0057
---

# DR-0045: The Test Ceiling Moves to 130,000 Because Removal Cannot Make the Room

Purpose: preserve the review that DR-0043 left open, what was read for removal first, why the test
ceiling moved one more 5,000 step, and when to look again.

See also: [DR-0010: Source-budget non-compensation](dr-0010-source-budget-non-compensation.md),
[DR-0019: The source budget counts code, not layout](dr-0019-layout-invariant-source-budget.md),
[DR-0043: The test ceiling moves to 125,000 because removal cannot make the
room](dr-0043-test-budget-step-125.md), whose step and whose revisit point this record replaces,
and the `test-budget-step-130` OpenSpec Change.

## Context

DR-0043 left its cleanup open and said the next review starts from its readings. On 2026-12-16 the
source-budget measure read 121,710 of 125,000 at `d4adff34a`, the head of `dev`, with 3,290 free.

The same day the lane `lane-write-lease-holder`, which makes a lane write admit only the Lease
holder's own process lineage, read 125,477 at `bb8909077`: its tests add 3,767, and the lane is
477 over the ceiling. It is ready to land otherwise: its full precheck passed on that tree (10,588
tests, one skipped, no finding), its model review chain covers it from `candidate/dev`, and its
Changes are archived except `repeated-test-helper-repair`, whose commit `de24f1845` is already
inside the measured tree. Its proof stopped on the ceiling alone. The lane `release-age-readers`,
set for 0.2.0-beta.16, landed on 2026-12-14 (`727845e74`); its tests already lie inside the
121,710 reading at `dev`.

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication and
superseded mechanics. The owner asked on 2026-11-26 for redundant code and parallel implementations
to be removed before any step, allowing one only where removal cannot make the room, and delegated
on 2026-11-25 that a measured batch which does not fit takes that order, cut first and then one
step, without coming back to the owner.

## Decision

- **The growing owner's own redundancy.** A fresh read-only reading on 2026-12-16 of the tests
  that `lane-write-lease-holder` adds at `bb8909077` relative to `d4adff34a` found 257 effective
  lines rated likely: 212 in repeated calls, repeated blocks and same-shape parametrizations, and
  45 in over-wrapping alone. It rated 104 more lines possible. Effective lines and line-equivalents
  are different measures of similar size, and over-wrapping is layout alone, which returns nothing
  on the layout-invariant line-equivalents (DR-0019). The lane had cut its redundant tests before
  the archive of `lane-write-lease-holder` at `25e1e2680`, at `ed383627d`, by 232 effective lines
  over twelve test files. The repository's rule that refuses two test helpers with the same
  function body reports 4 passed at the lane head; the copies it had found were given one home by
  `repeated-test-helper-repair` at `de24f1845`, inside the measured tree. DR-0043's reading of
  2026-12-13 was taken at `2721e65c2`, when the lane added 1,547 line-equivalents; that tree is not
  an ancestor of `bb8909077`, and the fresh reading replaces it.
- **The rest of the suite.** The scan of every module under `tests` at `2721e65c2` on 2026-12-13
  found four test groups of one shape within a file, about 20 lines, and no helper repeated across
  files. It was not read again for this review and is counted whole.
- **Why removal does not make the room.** Counted whole, every candidate returns less than the
  need: the fresh reading's 257 likely and 104 possible lines give 361, and with the scan's 20
  give 381 against the 477 over, before the 45 layout-only lines are set aside, which returns
  nothing on line-equivalents. The cleanup of the whole suite that the owner asked for on
  2026-11-26 has no lane and no proved candidate today.
- **The step.** The test ceiling moves one step, from 125,000 to 130,000 line-equivalents.
  (Replaced by [DR-0057](dr-0057-test-budget-step-135.md).)

## Alternatives Rejected

- **Hold `lane-write-lease-holder` until a cleanup of the whole suite makes the room:** the
  candidates return less than the need, and a lane whose proof passed on everything else would
  wait on cleanup work with no lane and no proved yield.
- **Take the step inside `lane-write-lease-holder`:** it would put the budget decision in a Change
  about lane write admission, as DR-0028 found with a row.
- **Compress or relabel tests:** invalid repairs under the product design contract and DR-0019.
- **Two steps at once:** DR-0010 allows one reviewed step at a time.

## Consequences and Boundary

- The ceiling leaves 8,290 free at `dev` on 2026-12-16 against 3,767 measured, and the lane fits
  with 4,523 to spare.
- The step makes room without making the suite smaller. The cleanup that the owner asked for on
  2026-11-26 stays open; the next review starts from the readings in this record.
- This record admits no growth by itself. Each later step needs its own review and a measured
  removal.
- Of DR-0043, this record replaces the step and the revisit point. Its review, its rejected
  alternatives and its other consequences stand as written.

## Evidence and Revisit

The session that builds the product decided the step on 2026-12-16 under the owner's delegation of
2026-11-25 and the order of 2026-11-26. Measurements: the source-budget readings of 2026-12-16 at
`d4adff34a` and `bb8909077`; the fresh read-only reading of the lane's added tests on 2026-12-16
at `bb8909077`; and the scan of the suite at `2721e65c2`. The design of the `test-budget-step-130`
Change and of the `test-budget-step-130-record-repair` Change that corrected this record state each
figure. Revisit when the tests reach 128,000, when 0.2.0 is tagged, or when the 0.3.0 reduction
lands, whichever comes first. That review starts from the readings above and from the cleanup's
own results. (Replaced by [DR-0057](dr-0057-test-budget-step-135.md).)
