---
subject: ethos:decision:test-budget-step-120
role: decision
state: canonical
decision_id: DR-0039
decision_status: superseded
date: 2026-12-03
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates: DR-0033
  updated_by: DR-0043
  superseded_by: DR-0043
---

# DR-0039: The Test Ceiling Moves to 120,000 for the Lanes and Rows That Wait

> Superseded by [DR-0043](dr-0043-test-budget-step-125.md) on 2026-12-13. This record no longer
> governs.

Purpose: preserve the review that DR-0033's revisit point required, what was removed first, why the
test ceiling moved one more 5,000 step, and when to look again.

See also: [DR-0010: Source-budget non-compensation](dr-0010-source-budget-non-compensation.md),
[DR-0019: The source budget counts code, not layout](dr-0019-layout-invariant-source-budget.md),
[DR-0033: The test ceiling moves to 115,000 for the built slices that
wait](dr-0033-test-budget-step-115.md),
whose step and whose revisit point this record replaces, and the `test-budget-step-120` OpenSpec
Change.

## Context

DR-0033 asked for a review when the tests reach 113,000 line-equivalents, and said that the review
reads coverage by test. That point was passed without one: DR-0036 records the tests at 114,272
on 2026-11-24. The review was made the next day, and the decision below states it.

On 2026-12-04 the source-budget measure read 114,388 of 115,000 at `6b5482cfe`, then the head of
`dev`, with 612 free. Work that waits was measured against that reading. The head of the lane
`rehearsal-admission` read 114,956 the same day, 568 over it. Stacked on `1018883ab` on
2026-12-03, where `dev` read the same 114,388, the three rows proposed for the 12-12 batch read
115,329, 941 over, and with the lane `peer-accepted-history` on top 115,647, 318 more. Together
that is 1,827 against 612 free.

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication and
superseded mechanics, and the owner's rule of 2026-11-01 asks for that removal first. On
2026-11-26 the owner asked for the redundant code and the parallel implementations to be removed
before any step, and allowed a step only where removal cannot make the room. That removal landed
on 2026-11-28 as `ec70b6696`. The owner decided on 2026-12-03 that the ceiling takes this step,
to 120,000, in a lane opened on 2026-12-04.

## Decision

- **The review that DR-0033 asked for.** On 2026-11-25 the whole suite ran once with per-test
  coverage contexts on `dev` at `3c6260017`. Of 9,788 tests, 2,089 run a product arc that no other
  test runs. The reading names no removable test, because a test that owns no arc may assert what
  no other test asserts. It names the files in which no test owns an arc, 102 of them. In 37 the
  subject is the repository's own tools and files, which the reading does not judge. Of the other
  65, 61 import the product, and their 5,966 line-equivalents, 5.2 percent of the tests, were the
  set chosen for a review of assertions. A reading of the seven largest of them, 310 cases, found
  one removable test of 15 lines, one undecided of 16, and no duplicate. The tests that own no arc
  in the other files were not read.
- **The one test that the sample named.** Six mutants proved it redundant on 2026-11-25 against
  the process adapter as `dev` held it at `3c6260017`. The Windows removal of 2026-11-28 changed
  that module and its tests, and the proof was not repeated. The test, 16 line-equivalents, stays
  until it is proved again.
- **Removed first.** The cleanup of 2026-11-28 (`ec70b6696`, 93 files) removed redundant code and
  parallel implementations. Measured at its parent and at the commit, the tests went from 114,708
  to 114,308 and the product from 84,980 to 84,911. It ships with 0.2.0-beta.13.
- **What the second search found.** A scouting sweep on 2026-12-03 at `1018883ab` read what the
  mechanical forms still find: four same-shape test groups, about 32 lines, and ten repeated
  statement runs worth a helper, about 94 lines as an upper bound. Tests that assert one behavior
  twice and superseded paths were estimated at about 216 lines more. None of these 342 lines is
  proved safe to cut, and they are physical lines, not line-equivalents.
- **What still needs the space.** The 1,827 line-equivalents of the context: 568 for
  `rehearsal-admission`, 941 for the three rows of the 12-12 batch and 318 for
  `peer-accepted-history`. Each is measured again when it enters. A lane for the forge commands
  was planned for 2026-12-04 and was not open on 2026-12-05; its tests are not measured and not
  counted.
- **Why not more removal now.** At its sample's rate the review of assertions returns about 60 of
  its 5,966, and with the 342 unproved lines counted whole, removal returns under 450. The work
  that waits is 1,215 over the 612 that were free. Removal is not expected to make the room,
  which is the owner's condition of 2026-11-26 for a step.
- **The step.** The test ceiling moves one step, from 115,000 to 120,000 line-equivalents.
  (Replaced by [DR-0043](dr-0043-test-budget-step-125.md).)

## Alternatives Rejected

- **Hold the waiting work for a later batch:** `peer-accepted-history` is set for the 12-12 batch,
  and `rehearsal-admission` is a gate row with twelve of its fourteen tasks done at `de95cc224`
  on 2026-12-05; each batch holds its own rows.
- **Review the assertions of the 61 files before the step:** the sample puts the yield near one
  percent of 5,966, about 60 where 1,215 lack room. It stays work of the lanes that touch those
  files.
- **Compress or relabel tests:** invalid repairs under the product design contract and DR-0019.
- **Two steps at once:** DR-0010 allows one reviewed step at a time.
- **Take the step inside the rehearsal lane:** it would put the budget decision in one lane and
  leave the others without space, as DR-0028 found with a row.

## Consequences and Boundary

- On `dev` at `5e1958eed` on 2026-12-05 the tests read 114,218. The move of ETHOS itself to
  Python 3.14 landed in between and removed the future-annotations import from 538 files under
  `tests`. That leaves 5,782 of the 120,000 against the 1,827 measured above.
- The step is not expected to hold 0.2.0 and what follows it: the forge lane, the rows of the
  later batches and the remainders of the gate rows come on top.
- This record admits no growth by itself. Each later step needs its own review and a measured
  removal.
- Of DR-0033, this record replaces the step and the revisit point. Its review, its rejected
  alternatives and its other consequences stand as written.

## Evidence and Revisit

The repository's owner decided the step on 2026-12-03, on the measured proposal of the session
that builds the product; that session read the ceilings and the head of `rehearsal-admission`
again on 2026-12-04, and the ceilings on `dev` at `5e1958eed` and that head at `de95cc224` on
2026-12-05. Measurements: the coverage reading of 2026-11-25 and its sample review; the
source-budget readings at the parent of `ec70b6696` and at that commit, at `6b5482cfe` and at
`5e1958eed`; the stacked reading of 2026-12-03 on `1018883ab`; the head of `rehearsal-admission`;
and the scouting sweep of 2026-12-03. The design of the `test-budget-step-120` Change states each
figure with its day and its commit, or for the three rows their patch. Revisit when the tests
reach 118,000, when the next beta after 0.2.0-beta.13 is tagged, or when the 0.3.0 reduction
lands, whichever comes first. That review starts from the coverage reading of 2026-11-25 and the
sweep's unproved lines. (Replaced by [DR-0043](dr-0043-test-budget-step-125.md).)
