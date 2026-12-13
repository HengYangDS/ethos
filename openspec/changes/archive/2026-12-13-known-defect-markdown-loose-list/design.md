# Design

## Context

See proposal.md, Why. Three facts of the source and one reproduction decide the entry's text.

- The rule is `src/ethos/repository/paradigm/markdown_spacing.py`: inside a list item, a block
  that follows the paragraph introducing it follows directly (module docstring; `_item_separators`
  at line 43). `canonical_spacing` (line 83) rewrites a file to that layout.
- `source-format` applies it after the native formatter: `list_spacing` in
  `src/ethos/adapters/gates/formatting.py` (line 211) passes every Markdown postimage through
  `canonical_spacing`.
- `markdown-lint` reports the same rule as `markdown_list_spacing:<path>:<line>` through
  `spacing_violations` (`src/ethos/adapters/gates/tool.py`, line 527).

Reproduced on 2026-12-13 with the release lane's own Prettier 3.10.2 (`proseWrap = "preserve"`,
`printWidth = 100`), in scratch files outside every repository: a fence right after its paragraph
is left alone in a tight list; Prettier inserts a blank line before it in a list with blank lines
between items, and in an item that holds a later paragraph. A fenced block can interrupt a
paragraph, so both layouts render the same.

## Goals / Non-Goals

**Goals:**

- The entry names what a person sees, the two tools and the condition that sets them against each
  other, what was reproduced, and what to do meanwhile, in the form every other entry uses.

**Non-Goals:**

- Choosing the repair: dropping the rule's clause for fences in loose items, or asking the shared
  rules' owner to change the rule text. That waits for the owner of the shared rules.

## Decisions

**One entry, no product change.** The entry is the carrier the owner chose on 2026-11-19 for known
defects; a repair is separate work.

**The entry cites the reporter's evidence as reported.** The two commit logs in rethinking-work
were read by its session, not here; the entry says so.

**`since` is `v0.2.0-beta.10`.** `f10df8694` (2026-11-12) added `markdown_spacing.py`, and
`git tag --contains f10df8694` begins at `v0.2.0-beta.10`.

## Risks / Trade-offs

- If the repair changes the rule, the entry leaves `defects/` with the release that ships it, as
  `resolved-defects-leave` set; nothing reads the entry today.
