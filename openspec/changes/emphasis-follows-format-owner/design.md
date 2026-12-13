# Design

## Context

See `proposal.md` — Why. The floor is
`.config/checks/markdownlint-cli2/.markdownlint-cli2.yaml`, shipped by the product and run beside
each repository's native increment; a repository cannot weaken it. Its `openspec/**` override
replaces the default config with an explicit rule list because official OpenSpec Markdown has no
formatter of its own.

Measurements of 2026-12-13, through the gate's own adapter (`src/ethos/adapters/gates/markdown.mjs`,
markdownlint-cli2 0.24.2 / markdownlint 0.42.2) and the governed repositories' Prettier 3.10.2:

- An `openspec/changes/probe/sample.md` holding `_underscore_` emphasis fails the current floor
  with four MD049 errors that expect asterisks; Prettier rewrites the same file's `*two*` to
  `_two_` and leaves `_one_` unchanged.
- With `MD049: { style: consistent }` that file passes, while a file mixing `_one_` with `*two*`
  still fails with two MD049 findings.
- Over ETHOS's own 1,873 `openspec/**/*.md` files, the asterisk pin and `consistent` both report
  no finding; `MD049: { style: underscore }` reports 82 findings in 8 files, archive records
  included.

## Goals / Non-Goals

- Goal: an OpenSpec document carries one emphasis style, and which marker it is belongs to the
  file's format owner.
- Non-goal: any other rule in the override. Prettier writes ATX headings, dash list markers and
  backtick fences, which the remaining pins already accept.
- Non-goal: the ownership model. A repository that wants official-OpenSpec ownership declares it,
  as ETHOS does.

## Decisions

1. `consistent`, not `underscore` and not removal. Underscore would force edits to immutable
   archive records (82 findings in 8 files) and would contradict ETHOS's own asterisk prose;
   removal would drop the only emphasis check. One style per document keeps a check that still
   fails a mixed file and passes both owners' output. The scope is exactly this: an OpenSpec
   document now passes with either marker, and for a repository whose `openspec/**` no declared
   formatter owns, no rule re-imposes one marker. That is deliberate — the official OpenSpec owner
   writes such prose, and ETHOS's own documents use asterisks throughout today — and the model
   review's comment of 2026-12-13 asked for it to be stated here.
2. Keep the rule inside the `openspec/**` override. The base config enables no emphasis rule, and
   non-OpenSpec Markdown is Prettier-owned in every governed repository, so a base-level rule would
   either duplicate or contradict it.
3. Say why in the header comment, which today explains the override by the absence of a formatter
   alone. The emphasis marker is the one style Prettier rewrites to a fixed choice, so the comment
   must state that the marker follows the file's format owner.

## Risks / Trade-offs

- A document may now choose underscores where no formatter owns it → accepted: the rule still
  forbids mixing, and no formatter is contradicted.
- A governed repository sees the fix only with the next installed product → it stays blocked until
  then; a per-repository exception would fracture the one shipped floor.

## Migration Plan

None beyond the edit: a value change and a regression test. Every document that passed before still
passes. Rollback is the reverse edit.

## Open Questions

None.
