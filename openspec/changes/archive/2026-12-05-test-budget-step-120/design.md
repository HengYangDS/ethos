# Design

## Context

See the [proposal](proposal.md) and DR-0039, the record that task 1.2 of this Change writes.
DR-0028 and DR-0033 took the previous test steps the same way. Each figure is a reading of the
source-budget measure in line-equivalents:

| Tree                                                 | Tests   | Product | Tools | Read on    |
| ---------------------------------------------------- | ------- | ------- | ----- | ---------- |
| `441f5ba45`, the parent of the cleanup               | 114,708 | 84,980  | 8,910 | 2026-12-05 |
| `ec70b6696`, the cleanup                             | 114,308 | 84,911  | 8,910 | 2026-12-05 |
| `1018883ab`, the head of `dev` on 2026-12-03         | 114,388 | 84,615  | 8,847 | 2026-12-03 |
| the same with the patch of the three 12-12 rows      | 115,329 | 85,559  | 8,847 | 2026-12-03 |
| the same plus `peer-accepted-history` at `d69d0b2eb` | 115,647 | 85,625  | 8,847 | 2026-12-03 |
| `6b5482cfe`, the head of `dev` on 2026-12-04         | 114,388 | 84,615  | 8,847 | 2026-12-04 |
| `de95cc224`, the head of `rehearsal-admission`       | 114,956 | 84,874  | 8,847 | 2026-12-05 |
| this lane on `dev` at `5e1958eed`                    | 114,218 | 84,370  | 8,824 | 2026-12-05 |

The three 12-12 rows are the release age, the forge templates and the first release of the list
spacing, stacked as one patch of 24 files; they have no commit. The lane `peer-accepted-history`
entered the stack as its diff without its OpenSpec paths. The head of `rehearsal-admission` read
the same 114,956 on 2026-12-04; its base `490f5cc55` differs from `6b5482cfe` in no file under
`src`, `tests` or `tools`. The other readings:

- The coverage reading of 2026-11-25 on `dev` at `3c6260017`: 9,788 tests, of which 2,089 run a
  product arc that no other test runs; 102 files in which no test does. In 37 of them the subject
  is the repository's own tools and files, which a reading of `src/ethos` does not judge; of the
  other 65, 61 import the product and hold 5,966 line-equivalents, 5.2 percent of the tests. The
  sample review read the seven largest of the 61 (310 cases, 1,787 physical lines): one removable
  test of 15 lines, one undecided of 16, no duplicate. Six mutants proved the removable test
  redundant that day; its module changed on 2026-11-28 and the proof was not repeated.
- The scouting sweep of 2026-12-03 at `1018883ab`: four same-shape test groups, about 32 lines;
  ten repeated statement runs worth a helper, about 94 lines as an upper bound; and about 216
  lines of tests that assert one behavior twice and of superseded paths, estimated by judgment.
  All are physical lines, and none is proved safe to cut.

## Goals / Non-Goals

Goals:

- One reviewed 5,000 step for the tests, with the removal that preceded it and its consumers
  recorded.

Non-Goals:

- A product or tools step. The table gives both readings.
- The sweep's removals. They stay input of the next review.
- The work of the lanes and rows that the space is for.

## Decisions

1. **One step of 5,000, in a lane of its own, before the lanes that need the room.**
   - **Rests on:** DR-0010's rule of one reviewed step; DR-0028's finding on a step inside a
     row; the readings above. Either waiting lane fits alone in the 612 that were free on
     2026-12-04; the second to land does not, and the three rows do not.
   - **Considered:** the step inside the rehearsal lane; two steps at once.
   - **Chosen because:** a step inside a row puts the budget decision in that row and leaves the
     others without space.
   - **Applies to:** the test ceiling only, from 115,000 to 120,000.
2. **The removal that DR-0010 asks for precedes this Change.**
   - **Rests on:** the cleanup `ec70b6696` of 2026-11-28 (93 files; the tests from 114,708 to
     114,308), which the owner placed in the batch of 0.2.0-beta.13 on 2026-11-27; the coverage
     reading of 2026-11-25 and its sample review; the scouting sweep of 2026-12-03.
   - **Considered:** landing the sweep's mechanical part in this Change.
   - **Chosen because:** its about 126 lines are unproved, and each cut needs a test run to prove
     it. Counted whole they would not change the result: with the 216 lines of judgment and a
     review of assertions at its sample's rate, about 60 of 5,966, removal returns under 450 by
     estimate, where the measured work is 1,215 over the free space.
   - **Applies to:** the record's parts on the review, the removal and the second search. This
     Change cuts no test; the one test that the sample named is proved again before it is cut.
3. **The necessity is stated from measured heads and stacked patches, not from estimates of
   unbuilt work.**
   - **Rests on:** 1,827 line-equivalents (568, 941 and 318) against 612 free on 2026-12-04, and
     against 782 free at the landing head.
   - **Considered:** adding an estimate of the forge lane's tests.
   - **Chosen because:** the measured work alone exceeds the free space by more than removal is
     expected to return.
   - **Applies to:** the figures in DR-0039. They are no budget for any lane, and each lane is
     measured again when it enters.
4. **The record is DR-0039.**
   - **Rests on:** the Docs Registry: a record takes the highest number in the directory plus
     one when it is committed in its lane, no number is reserved, and of two lanes that take one
     number the one that lands second takes the next. `dev` holds DR-0038 as its highest.
   - **Considered:** DR-0040, which leaves 0039 to the lane `peer-accepted-history`: that lane
     committed a record under 0039 on 2026-11-30 and has not landed. This Change first took
     DR-0040.
   - **Chosen because:** that form reserves a number for a lane that has not landed, which the
     registry rules out. This lane lands first and takes 0039; the peer lane takes the next
     number at its landing.
   - **Applies to:** the record's file name and identity, `docs/decisions/README.md`, and the
     marks in DR-0033.

## Risks / Trade-offs

- The space is shared: a lane that grows takes from the others. DR-0039 names the revisit point
  at 118,000.
- The step is not expected to hold 0.2.0 and what follows it; DR-0039 says so.
- The sweep's lines and the review of assertions are unproved; the next review starts from them.
- The lane waited a day behind the supply refresh and the move to Python 3.14. Its readings were
  taken again on `dev` at `5e1958eed`, and the record states both.
