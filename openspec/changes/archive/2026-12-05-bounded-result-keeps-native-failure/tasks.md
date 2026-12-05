# Tasks

## 1. Excerpt at the budget

- [x] 1.1 In `apply_payload_budget`, bound every carried `process_failure` — nested in a kept
      entry or the entry itself — to its identifying fields and first 20 output lines with an
      omitted-line count, before the size decision. Done when a unit test with a failure carrying
      long stderr keeps the excerpt inline and fails on the base.
- [x] 1.2 State the kept form in the function's docstring. Done when the docstring names the
      excerpt and the detail remainder.

## 2. Regression

- [x] 2.1 Add one unit test: an over-budget result whose entry carries a process failure keeps
      code, reason, command and first output lines inline; the full text stays in detail; the
      bounded result fits; `expand_result` returns the full result. Done when it fails on the base
      and passes with 1.1.
- [x] 2.2 The existing budget regressions — small entries, scalar reduction, moved entries,
      truncation and detail retention — pass unchanged. Done when they pass whole.
- [x] 2.3 Cap each kept identity field and line, read stdout when stderr is only whitespace, and
      give up ordinary entries before excerpts. Done when four tests cover the caps, the stream
      fallback, a failure entry's own fields, and an excerpt surviving the trim order.

## 3. Record

- [x] 3.1 Record the defect in `defects/bounded-result-drops-native-failure.md` with
      `state = "open"`, `since = "v0.2.0-alpha.5"` and its workaround. No gate reads `defects/`,
      so completion is that the entry is tracked and Prettier accepts it.

## Workflow follow-up

- The fix enters the release after 0.2.0-beta.13; the defect entry's `fixed_in` stays empty until
  that release exists.
