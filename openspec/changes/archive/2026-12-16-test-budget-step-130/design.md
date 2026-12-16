# Design

## Context

See the [proposal](proposal.md) and DR-0045, the record that task 1.2 of this Change writes.
DR-0028, DR-0033, DR-0039 and DR-0043 took the previous test steps the same way. Each figure is a
reading of the source-budget measure in line-equivalents, read on 2026-12-16 between 19:54 and
19:56:

| Tree                                               | Tests   | Product | Tools |
| -------------------------------------------------- | ------- | ------- | ----- |
| `d4adff34a`, the head of `dev`                     | 121,710 | 87,840  | 8,828 |
| `bb8909077`, the head of `lane-write-lease-holder` | 125,477 | 89,833  | 8,828 |

Both trees carry the same ceiling, 125,000 for tests, 90,000 for product and 10,000 for tools.
`dev` therefore has 3,290 free, and the lane needs 3,767: it is 477 over. The lane
`release-age-readers`, set for 0.2.0-beta.16, landed on 2026-12-14 (`727845e74`); its tests
already lie inside the 121,710 reading at `dev`.

The removals read for this review:

- The fresh read-only reading of the tests that `lane-write-lease-holder` adds at `bb8909077`
  relative to `d4adff34a`, on 2026-12-16: 257 effective lines rated likely, 212 in repeated calls,
  repeated blocks and same-shape parametrizations and 45 in over-wrapping alone, and 104 more
  rated possible. Effective lines and line-equivalents are different measures of similar size.
  Over-wrapping is layout alone and returns nothing on line-equivalents (DR-0019). Counted whole,
  257 and 104 give 361, and with the scan's 20 give 381 against the 477 over.
- The lane cut its redundant tests at `ed383627d`, by 232 effective lines over twelve test files,
  before the archive of `lane-write-lease-holder` at `25e1e2680`. `repeated-test-helper-repair` is
  open at that head; its commit `de24f1845`, inside the measured tree, gave the two repeated
  helpers one home, and the rule that refuses two helpers with the same function body
  (`tests/architecture/test_parallel_implementations.py`) reports 4 passed at `bb8909077`.
- DR-0043's reading of 2026-12-13 was taken at `2721e65c2`, when the lane added 1,547
  line-equivalents; that tree is not an ancestor of `bb8909077`, and the fresh reading replaces it.
- The scan of every module under `tests` at `2721e65c2` on 2026-12-13 found four same-shape groups
  within a file, about 20 lines, and no helper repeated across files. It was not read again.

## Goals / Non-Goals

Goals:

- One reviewed 5,000 step for the tests, with the removal that precedes it and the work it is for
  recorded.

Non-Goals:

- A product or tools step. The table gives both readings: product has 167 free and tools 1,172.
- Cutting the tests of `lane-write-lease-holder`. The lane made its own cut before its archive; a
  cut after the archive would be unowned work, and the readings above bound what a cut could
  return.
- The work of the lanes that the space is for.

## Decisions

1. **One step of 5,000, in a lane of its own, before the lanes that need the room.**
   - **Rests on:** DR-0010's rule of one reviewed step; DR-0028's finding on a step inside a row;
     the readings above.
   - **Considered:** the step inside `lane-write-lease-holder`, whose proof stopped on the ceiling;
     two steps at once.
   - **Chosen because:** a step inside that lane would put the budget decision in a Change about
     lane write admission, as DR-0028 found with a row.
   - **Applies to:** the test ceiling only, from 125,000 to 130,000.
2. **Removal precedes the step, and the step is taken because removal cannot make the room.**
   - **Rests on:** the owner's words of 2026-11-26, that redundant code and parallel
     implementations go first and a step only where removal cannot make the room; the readings
     above.
   - **Considered:** holding `lane-write-lease-holder` until a cleanup of the whole suite makes the
     room.
   - **Chosen because:** counted whole, every candidate returns less than the need. The fresh
     reading's 257 likely and 104 possible lines give 361, and the scan's 20 give 381 against the
     477 over, before the 45 layout-only lines are set aside, which returns nothing on
     line-equivalents; the cleanup of 2026-11-26 has no lane and no proved candidate today, and a
     cut inside an archived Change is unowned work.
   - **Applies to:** the record's parts on the removal and the necessity. This Change cuts no test.
3. **The necessity is stated from measured heads, not from estimates of unbuilt work.**
   - **Rests on:** the table above.
   - **Considered:** counting a lane that is not yet measured.
   - **Chosen because:** the measured work alone is over the free space by more than removal can
     return; a lane that is not measured is named and not counted.
   - **Applies to:** the figures in DR-0045. They are no budget for any lane, and each lane is
     measured again when it enters.
4. **The record is DR-0045.**
   - **Rests on:** the Docs Registry: a record takes the highest number in the directory plus one
     when it is committed in its lane, and `dev` holds DR-0044 as its highest. No open lane of this
     repository adds a record on 2026-12-16.
   - **Applies to:** the record's file name and identity, `docs/decisions/README.md`, and the marks
     in DR-0043. A lane that lands a DR-0045 first takes the number; this Change renumbers at its
     landing if that happens.

## Risks / Trade-offs

- The space is shared: a lane that grows takes from the others. DR-0045 names the revisit point.
- The step makes room without making the suite smaller. The cleanup the owner asked for on
  2026-11-26 stays open, and the next review starts from the readings above.
- The fresh reading is in effective lines and the ceiling in line-equivalents; counted whole it is
  generous to removal, and the conclusion holds under both measures.
- For the rest of the suite the record rests on the 2026-12-13 scan, not read again.

## Migration Plan

None: one number in this repository's own declaration, read by the source-budget gate alone.

## Open Questions

None.
