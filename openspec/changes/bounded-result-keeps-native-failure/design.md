# Design

## Context

See the [proposal](proposal.md). Three facts decide the shape of the fix:

- The budget applies to every command's JSON result (`src/ethos/result.py:194`). In the reported
  case the failing entry was `accepted_update`, reduced at the scalar branch
  (`result.py:221-225`): a mapping larger than 1 KiB keeps its scalar fields and is named in
  `bound.partial`.
- `process_failure` is written by several producers — `promotion.py:306`, `release.py:436`, gate
  runners and lane lifecycle — always with `code`, `reason`, `command`, `cwd`, `cause` and an
  `observation` mapping whose `stdout`/`stderr` hold the native text
  (`src/ethos/adapters/process.py:69-78`).
- The failing-step excerpt already establishes the form to reuse: `_inline_step`
  (`result.py:341`) keeps an action's id, verdict, exit code and first 20 output lines
  (`_INLINE_LINES`).

## Goals / Non-Goals

Goals:

- A reader of a bounded result can tell why a native failure happened without opening detail.
- One rule bounds every process failure the same way.

Non-Goals:

- Renaming `git_effect_cas_rejected` or splitting it into hook-caused and ref-moved codes. That
  changes a gap code's identity and its readers; it is a separate decision.
- Changing what a command reports when its result fits the budget. The full result is unchanged.

## Decisions

1. **Bound the excerpt at the budget, not at each producer.**
   - **Rests on:** the loss happens in one place, and several producers write the same shape.
   - **Alternatives:** teaching each producer to put its stderr into a summary field; refused
     because it duplicates the text on the unbounded path and would diverge per producer.
2. **Keep the excerpt under the same `process_failure` key.**
   - **Rests on:** the full result already uses that key, so a reader that understands the full
     result understands the excerpt; `expand_result` excludes `data` from its comparison.
3. **Bound by lines with an explicit omitted count.**
   - **Rests on:** the existing 20-line convention for failing steps; the count keeps truncation
     visible instead of silent. The excerpt reads stderr and falls back to stdout, so a
     diagnostic stream is not displaced by a command's progress output.

## Risks / Trade-offs

- The excerpt adds up to about 1 KiB to a bounded entry; the existing loop that drops entries
  after the budget still applies, so a result can still be reduced to fit.
- The excerpt copies bytes the full result already redacts; it opens no new disclosure.
- A reader still needs `bound.detail` for the complete output; the excerpt serves the common
  case and does not replace it.

## Migration Plan

None: the change adds an excerpt inside entries the bounded result already shortens.
