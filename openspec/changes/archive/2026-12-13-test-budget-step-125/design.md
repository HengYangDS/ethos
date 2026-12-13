# Design

## Context

See the [proposal](proposal.md) and DR-0043, the record that task 1.2 of this Change writes.
DR-0028, DR-0033 and DR-0039 took the previous test steps the same way. Each figure is a reading of
the source-budget measure in line-equivalents, taken on 2026-12-13:

| Tree                                               | Tests   | Product | Tools |
| -------------------------------------------------- | ------- | ------- | ----- |
| `9eab17bf2`, the head of `dev`                     | 119,225 | 86,448  | 8,828 |
| `2721e65c2`, the head of `lane-write-lease-holder` | 120,772 | 87,470  | 8,828 |
| `ab4d33c86`, the head of `stat-cache-fixture`      | 119,237 | 86,448  | 8,828 |

Both lanes start from `9eab17bf2`. The lane `release-age-readers` started from it on 2026-12-13
and holds no tests yet; its prototype of 2026-11-26 added about 475 physical lines of tests, a
figure its session gave and that this Change does not count.

The other readings:

- An independent read-only reading of the tests that `lane-write-lease-holder` adds, on
  2026-12-13: eleven redundancies rated likely or better, about 242 effective lines (shared
  helpers and fixtures for repeated bindings and requests, three groups merged into parametrized
  tests, and assertions that another test of the same input already makes), and seven more rated
  possible, about 45. Effective lines and line-equivalents are different measures of similar size.
- A scan of every module under `tests` at `2721e65c2` on 2026-12-13 for test functions of one
  shape within a file, constants aside, and for helper functions that repeat across files: four
  same-shape groups, about 20 lines, and no repeated helper.
- DR-0039's inputs, not read again: the coverage reading of 2026-11-25 and its sample review, and
  the scouting sweep of 2026-12-03 (about 126 lines by the mechanical forms and about 216 by
  judgment, none proved safe to cut).

## Goals / Non-Goals

Goals:

- One reviewed 5,000 step for the tests, with the removal that precedes it and the work it is for
  recorded.

Non-Goals:

- A product or tools step. The table gives both readings.
- The cut of `lane-write-lease-holder`'s redundant tests. That lane makes it and proves it with its
  own tests before it lands.
- The work of the lanes that the space is for.

## Decisions

1. **One step of 5,000, in a lane of its own, before the lanes that need the room.**
   - **Rests on:** DR-0010's rule of one reviewed step; DR-0028's finding on a step inside a row;
     the readings above.
   - **Considered:** the step inside `lane-write-lease-holder`, whose readiness refused it on the
     ceiling; two steps at once.
   - **Chosen because:** a step inside that lane would put the budget decision in a Change about
     lane write admission and leave `release-age-readers` to wait for it.
   - **Applies to:** the test ceiling only, from 120,000 to 125,000.
2. **Removal precedes the step, and the step is taken because removal cannot make the room.**
   - **Rests on:** the owner's words of 2026-11-26, that redundant code and parallel
     implementations go first and a step only where removal cannot make the room; the readings
     above.
   - **Considered:** holding `lane-write-lease-holder` until a cleanup of the whole suite makes
     the room.
   - **Chosen because:** counted whole, every candidate named above returns less than the need.
     Removing all 287 lines of the lane's reading leaves its tests about 1,260 over `dev`, with 12
     more for `stat-cache-fixture`; adding the sweep's 342 unproved lines and the scan's 20 to the
     775 free gives 1,137. The lane would still not fit, and `release-age-readers` comes on top.
   - **Applies to:** the record's parts on the removal and the necessity. This Change cuts no test.
3. **The necessity is stated from measured heads, not from estimates of unbuilt work.**
   - **Rests on:** the table above.
   - **Considered:** counting the prototype figure of `release-age-readers`.
   - **Chosen because:** the measured work alone exceeds the free space by more than removal can
     return; the unmeasured lane is named and not counted.
   - **Applies to:** the figures in DR-0043. They are no budget for any lane, and each lane is
     measured again when it enters.
4. **The record is DR-0043.**
   - **Rests on:** the Docs Registry: a record takes the highest number in the directory plus one
     when it is committed in its lane, and `dev` holds DR-0042 as its highest. No open lane adds a
     record on 2026-12-13.
   - **Applies to:** the record's file name and identity, `docs/decisions/README.md`, and the
     marks in DR-0039.

## Risks / Trade-offs

- The space is shared: a lane that grows takes from the others. DR-0043 names the revisit point.
- The step makes room without making the suite smaller. The cleanup the owner asked for on
  2026-11-26 stays open, and the next review starts from the readings above.
- The lane's reading of its own tests is a reading of source, not a run; the lane proves each cut
  with its tests, and what it cuts is measured again at its landing.
