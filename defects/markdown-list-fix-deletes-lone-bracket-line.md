---
title: "The Markdown list rule reads a line of one `>` as blank, and its fix deletes it"
state: "open"
since: "v0.2.0-beta.10"
workaround: >-
  Keep a line that holds only `>` out of the lines just before a list item: join a closing bracket
  to the line above it, or end the block with another line.
---

A line counts as a separator when it is empty once every `>` is removed (`markdown_spacing.py`
line 27 at dev 1b38ef741). A lone `>` that ends an HTML block, an indented or unclosed fenced code
block or a paragraph, or an empty quote line, is then counted among the blank lines before the next
list item, and the fix replaces those lines (line 92), so the rendered HTML changes. The same fix
writes the quote marker without its indentation (line 91); a probe found a nested quote's line
moved to the left margin (form F3). The forms come from probes with Prettier 3.10.1 on 2026-12-01;
here only source was read and nothing was run, and the workaround is inferred from that reading.
