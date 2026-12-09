---
title: "The Markdown list rule reads a line of one `>` as blank, and its fix deletes it"
state: "open"
since: "v0.2.0-beta.10"
workaround: >-
  Keep a line that holds only `>` out of the lines just before a list item: join a closing bracket
  to the line above it, or end the block with another line (inferred from the source, not run).
---

A line counts as a separator when it is empty once every `>` is removed
(`src/ethos/repository/paradigm/markdown_spacing.py:25-27` at dev 1b38ef741). A line that holds only
`>` is then counted among the blank lines before the next list item in four cases: when it ends an
HTML block; when it ends an indented or an unclosed fenced code block; when it ends a paragraph; and
when it is an empty quote line. `canonical_spacing`, which the source-format gate's fix runs,
replaces those lines (line 92), so the rendered HTML changes. The same function writes the quote
marker without its indentation (line 91), and another session's probe found a nested quote's line
moved to the left margin. The forms come from that session's probes of 2026-12-01, compared with
Prettier 3.10.1; here only the source was read and nothing was run. The rule first appears in
v0.2.0-beta.10.
