# Design

## Context

See the [proposal](proposal.md) and DR-0057, the record that task 1.2 of this Change writes.
DR-0028, DR-0033, DR-0039, DR-0043 and DR-0045 took the previous test steps the same way. Each
figure is a reading of the source-budget measure in line-equivalents, read on this host on
2026-12-25 after 23:57:

| Tree                                       | Tests   | Product | Tools |
| ------------------------------------------ | ------- | ------- | ----- |
| `d9004796f`, the head of `dev`             | 129,824 | 94,017  | 8,831 |
| `4cb43cdf6`, the head of `lane-operations` | 130,248 | 94,344  | 8,831 |

Both trees carry the same ceiling, 130,000 for tests, 95,000 for product and 10,000 for tools.
`dev` therefore has 176 free, and the lane needs 424: it is 248 over. The lane adds 2,314
tokens of product code (327 line-equivalents) and 3,092 tokens of tests (424 line-equivalents):
`tests/unit/lanes/lease/test_revoke.py` 1,892, `tests/unit/lanes/retirement/test_absorbed_ref_lease.py`
1,012, `tests/unit/lanes/retirement/test_absorbed_ref_retirement.py` +296, and
`tests/unit/lanes/retirement/test_absorbed_ref_hook_agreement.py` -108.

The removals read for this review:

- A fresh read-only reading on 2026-12-25 of the tests that `lane-operations` adds at
  `4cb43cdf6` relative to `d9004796f` found about 350 to 400 tokens (about 50 line-equivalents)
  removable without losing added-line coverage: folding the preview `next_action` test into the
  first test (about 70), one helper for the repeated expired-lease setup (about 90), dropping one
  of two coordinate rows that reach the same condition (14), removing one duplicate lease-state
  assertion (12), removing repeated "deletes nothing" probes (about 40), and returning the
  relocated legacy-role test to the shared helper it used before the move (about 62). The
  authorization continuation test (108 tokens) covers a branch moved out of `absorbed.py` and
  could go without losing an added line.
- Every other test covers a distinct branch of the new revoke verb or of absorbed-ref lease
  revocation: the store-unavailable and uncertain-commit tests each reach their own `except`
  branch in `revoke.py` and `absorbed_lease.py`, and the refusal tests each name a distinct gap.
  Cutting 1,804 tokens, 58 percent of the added tests, would drop those branches.
- The lane is archived at `4cb43cdf6`; a cut after its archive would be unowned work, and the
  readings above bound what a cut could return.

## Goals / Non-Goals

Goals:

- One reviewed 5,000 step for the tests, with the removal that precedes it and the work it is for
  recorded.

Non-Goals:

- A product or tools step. The table gives both readings: product has 656 free and tools 1,169.
  The product recheck point at 93,000 is reached (94,017 at `dev`), and the review that answers
  it is DR-0056 in the lane `docs-contract-closeout`; this Change does not move the product
  ceiling.
- Cutting the tests of `lane-operations`. The lane is archived; a cut after the archive would be
  unowned work, and the reading above bounds what a cut could return.
- The work of the lanes that the space is for.

## Decisions

1. **One step of 5,000, in a lane of its own, before the lane that needs the room.**
   - **Rests on:** DR-0010's rule of one reviewed step; DR-0028's finding on a step inside a row;
     the readings above.
   - **Considered:** the step inside `lane-operations`, whose proof stopped on the ceiling; two
     steps at once.
   - **Chosen because:** a step inside that lane would put the budget decision in a Change about
     lease revocation, as DR-0028 found with a row.
   - **Applies to:** the test ceiling only, from 130,000 to 135,000.
2. **Removal precedes the step, and the step is taken because removal cannot make the room.**
   - **Rests on:** the owner's words of 2026-11-26, that redundant code and parallel
     implementations go first and a step only where removal cannot make the room; the fresh
     reading above; DR-0056's sentence that a Change needing more test room than the free space
     brings its own review with a measured removal first.
   - **Considered:** holding `lane-operations` until a cleanup of the whole suite makes the room.
   - **Chosen because:** counted whole, the fresh reading returns about 400 tokens (about 50
     line-equivalents) against the 1,804 tokens (248 line-equivalents) needed, and the cleanup of
     2026-11-26 has no lane and no proved candidate today.
   - **Applies to:** the record's parts on the removal and the necessity. This Change cuts no
     test.
3. **The necessity is stated from measured heads, not from estimates of unbuilt work.**
   - **Rests on:** the table above.
   - **Considered:** counting a lane that is not yet measured.
   - **Chosen because:** the measured work alone is over the free space by more than removal can
     return; a lane that is not measured is named and not counted.
   - **Applies to:** the figures in DR-0057. They are no budget for any lane, and each lane is
     measured again when it enters.
4. **The record is DR-0057.**
   - **Rests on:** the Docs Registry: a record takes the highest number in the directory plus one
     when it is committed in its lane, and `dev` holds DR-0055 as its highest. The open lane
     `docs-contract-closeout` holds DR-0056 in its tree.
   - **Applies to:** the record's file name and identity, `docs/decisions/README.md`, and the
     marks in DR-0045. If DR-0056 lands first, DR-0057 is still the next free number; if this
     lane lands first, DR-0057 stands and the other lane's DR-0056 lands below it.

## Risks / Trade-offs

- The space is shared: a lane that grows takes from the others. DR-0057 names the revisit point.
- The step makes room without making the suite smaller. The cleanup the owner asked for on
  2026-11-26 stays open, and the next review starts from the readings above.
- The fresh reading is in tokens and effective lines, and the ceiling in line-equivalents; the
  reading is generous to removal, and the conclusion holds under both measures.
- `docs-contract-closeout` also edits `[source_budget]` in `policy.toml` (`recheck` and
  `reviewed_version` on the lines below `terminal`); this Change edits only the `terminal` line,
  and whichever lane lands second refreshes onto the other.

## Migration Plan

None: one number in this repository's own declaration, read by the source-budget gate alone.

## Open Questions

None.
