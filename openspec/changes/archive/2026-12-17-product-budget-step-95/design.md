# Design

## Context

See the [proposal](proposal.md) and DR-0047, the record that task 1.2 of this Change writes.
DR-0025, DR-0036 and DR-0045 took the previous steps the same way. Each figure is a reading of the
source-budget measure in line-equivalents, read on 2026-12-17 between 11:42 and 11:43:

| Tree                                              | Product | Tests   | Tools |
| ------------------------------------------------- | ------- | ------- | ----- |
| `4f99bfbfb`, the head of `dev`                    | 89,833  | 125,477 | 8,828 |
| `1a5f4abd4`, the head of `docs-paradigm-terminal` | 90,051  | 125,797 | 8,828 |

Both trees carry the same ceilings before this Change: 90,000 for product, 130,000 for tests and
10,000 for tools. `dev` therefore has 167 free, and the lane needs 218: it is 51 over. `4f99bfbfb`
is `dev`, `main` and `candidate/dev` on 2026-12-17.

The removals read for this review:

- The lane's added product code was read over its seven files at `1a5f4abd4`: 1,546 code tokens,
  218 line-equivalents by the ceiling's own measure (`documents.py` +1,274 tokens, `gap.py` +202,
  `declaration.py` +79, `registry.py` +25, `paradigm_repair.py` +13, `repair.py` −28,
  `page_repair.py` −19). It is new functions, one helper moved between modules, new module
  constants and the `decision_fields` declaration check; each answers a scenario of the archived
  Change's spec (`document-metadata-keys`, `decision-record-form`, the decision fields and the
  byte-order mark).
- A scan of `src/ethos` at `1a5f4abd4` found no top-level definition named nowhere else and no
  two function bodies of three or more statements that are identical.
- The lane's own trims before the archive: `page_repair._visible_status` lost its own fence loop
  to the shared `code_block_lines` (−19 tokens), and `carrier_text` moved from `repair.py` to
  `gap.py` at the same size.
- A fresh read-only pass over the same diff found only small merges: inlining one-caller helpers
  (`_outside_repair` about 27 tokens, `_role_fix` 16, `_is_day` 16, `_prose` 10), one front-matter
  parse shared by `_departure_gaps` and `_metadata_key_gaps` (about 8), one compiled record-name
  pattern in place of two (about 8), `records` as a list of numbers (about 8), a single
  `splitlines()` call (about 4), and shorter guards (about 4). They sum to about 112 tokens; the
  upper bound is about 115 tokens (16 line-equivalents), and a generous cap is 130 tokens (18)
  against the 358 the lane is over. Every other function and constant backs a scenario the tests
  assert directly: `_metadata_key_gaps`, `_decision_form_gaps`, `_index_gaps`, `_body`,
  `code_block_lines`, `carrier_text`, `with_mark`, `without_mark` and the `decision_fields`
  validator.

## Goals / Non-Goals

Goals:

- One reviewed 5,000 step for the product ceiling, with the removal that precedes it and the work
  it is for recorded.

Non-Goals:

- A test or tools step. The table gives both readings: tests have 4,523 free and tools 1,172.
- Cutting the product code of `docs-paradigm-terminal`. The lane is archived; a cut after the
  archive would be unowned work, and the reading above bounds what a cut could return.
- The work of the lane that the space is for.

## Decisions

1. **One step of 5,000, in a lane of its own, before the lane that needs the room.**
   - **Rests on:** DR-0010's rule of one reviewed step; DR-0028's finding on a step inside a row;
     the readings above.
   - **Considered:** the step inside `docs-paradigm-terminal`, whose proof stopped on the ceiling;
     two steps at once.
   - **Chosen because:** a step inside that lane would put the budget decision in a Change about
     the docs paradigm, as DR-0028 found with a row.
   - **Applies to:** the product ceiling only, from 90,000 to 95,000.
2. **Removal precedes the step, and the step is taken because removal cannot make the room.**
   - **Rests on:** the owner's words of 2026-11-26, that redundant code and parallel
     implementations go first and a step only where removal cannot make the room; the readings
     above.
   - **Considered:** holding `docs-paradigm-terminal` until a cleanup of the product makes the
     room.
   - **Chosen because:** the product's scan finds no dead top-level definition and no identical
     function body, and the lane's added code is the scenarios of its spec; the candidates return
     at most about 130 tokens (18 line-equivalents) against the 358 needed, and the ceiling has
     167 free at `dev` against the lane's 218.
   - **Applies to:** the record's parts on the removal and the necessity. This Change cuts no
     product code.
3. **The necessity is stated from measured heads, not from estimates of unbuilt work.**
   - **Rests on:** the table above.
   - **Considered:** counting a lane that is not yet measured.
   - **Chosen because:** the measured lane alone is over the free space by more than removal can
     return; a lane that is not measured is named and not counted.
   - **Applies to:** the figures in DR-0047. They are no budget for any lane, and each lane is
     measured again when it enters.
4. **The record is DR-0047.**
   - **Rests on:** the Docs Registry: a record takes the highest number in the directory plus one
     when it is committed in its lane, and `dev` holds DR-0046 as its highest. No open lane of
     this repository adds a record on 2026-12-17.
   - **Applies to:** the record's file name and identity, `docs/decisions/README.md`, and the marks
     in DR-0036. A lane that lands a DR-0047 first takes the number; this Change renumbers at its
     landing if that happens.

## Risks / Trade-offs

- The space is shared: a lane that grows takes from the others. DR-0047 names the revisit point.
- The step makes room without making the product smaller. The cleanup the owner asked for on
  2026-11-26 stays open, and the next review starts from the readings above.
- The lane's added code was read from its diff for this review; it is no budget for any lane.

## Migration Plan

None: one number in this repository's own declaration, read by the source-budget gate alone.

## Open Questions

None.
