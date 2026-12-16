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
`release-age-readers`, set for 0.2.0-beta.16, starts after it with tests that are not measured yet.

The removals read for this review:

- DR-0043's independent read-only reading of the tests that `lane-write-lease-holder` adds, on
  2026-12-13: eleven redundancies rated likely or better, about 242 effective lines, and seven
  more rated possible, about 45. The lane cut what its tests proved redundant before its head
  `25e1e2680`, which archives it.
- The repository's own rule refuses two test helpers that carry the same function body
  (`tests/architecture/test_parallel_implementations.py`). At the lane head it reports 4 passed:
  the two copies it found in the lane's tests were given one home by `repeated-test-helper-repair`,
  a Change on the same lane that is not yet archived. That repair removes tens of lines; it is
  counted below as unproved.
- The scan of every module under `tests` at `2721e65c2` on 2026-12-13 found four same-shape groups
  within a file, about 20 lines, and no helper repeated across files.

## Goals / Non-Goals

Goals:

- One reviewed 5,000 step for the tests, with the removal that precedes it and the work it is for
  recorded.

Non-Goals:

- A product or tools step. The table gives both readings: product has 167 free and tools 1,172.
- Cutting the tests of `lane-write-lease-holder`. Its Changes are archived; a cut after the
  archive would be unowned work, and the readings above bound what a cut could return.
- The work of the lanes that the space is for.

## Decisions

1. **One step of 5,000, in a lane of its own, before the lanes that need the room.**
   - **Rests on:** DR-0010's rule of one reviewed step; DR-0028's finding on a step inside a row;
     the readings above.
   - **Considered:** the step inside `lane-write-lease-holder`, whose proof stopped on the ceiling;
     two steps at once.
   - **Chosen because:** a step inside that lane would put the budget decision in a Change about
     lane write admission, whose Changes are already archived, and leave `release-age-readers` to
     wait for it.
   - **Applies to:** the test ceiling only, from 125,000 to 130,000.
2. **Removal precedes the step, and the step is taken because removal cannot make the room.**
   - **Rests on:** the owner's words of 2026-11-26, that redundant code and parallel
     implementations go first and a step only where removal cannot make the room; the readings
     above.
   - **Considered:** holding `lane-write-lease-holder` until a cleanup of the whole suite makes the
     room.
   - **Chosen because:** counted whole, every candidate returns less than the need. The whole of
     DR-0043's reading, 287 lines, and the scan's 20 give 307 against the 477 over; the cleanup of
     2026-11-26 has no lane and no proved candidate today, and a cut inside an archived Change is
     unowned work. Even with both counted and the repair's unproved tens of lines, the lane would
     still not fit, and `release-age-readers` comes on top.
   - **Applies to:** the record's parts on the removal and the necessity. This Change cuts no test.
3. **The necessity is stated from measured heads, not from estimates of unbuilt work.**
   - **Rests on:** the table above.
   - **Considered:** counting `release-age-readers` by estimate.
   - **Chosen because:** the measured work alone is over the free space by more than removal can
     return; the unmeasured lane is named and not counted. `lane-write-lease-holder` offered 475
     physical lines of tests as a prototype figure on 2026-11-26, and that figure is not a reading
     of this measure and is not counted either.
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
- `repeated-test-helper-repair` removes lines that this Change counts as unproved; if it lands
  first, the lane's need falls below 477 over and this step is still the one that fits it under the
  ceiling.

## Migration Plan

None: one number in this repository's own declaration, read by the source-budget gate alone.

## Open Questions

None.
