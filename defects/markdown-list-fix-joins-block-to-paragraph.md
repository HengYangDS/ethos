---
title: >-
  The Markdown list rule removes the blank line before a block that cannot interrupt a paragraph
state: "open"
since: "v0.2.0-beta.10"
workaround: >-
  Fence the code block and start the nested ordered list at 1; for an empty first item or an HTML
  line such as a span, none known.
---

Inside a list item the rule wants no blank line between a paragraph and the block after it
(`markdown_spacing.py` line 48 at dev 1b38ef741): the check reports the blank line (line 78) and
`fix` deletes it (line 92). In CommonMark an indented code block, an ordered list that starts at a
number other than 1, a list whose first item is empty and an HTML block of the inline kind cannot
interrupt a paragraph, so after the fix they become the paragraph's own lines and the rendering
changes. These four forms come from probes with Prettier 3.10.1 on 2026-11-30 and 2026-12-01
(cases a, d, F9, G2); here only source was read and nothing was run. No governed file held such a
form on 2026-11-30. The rule's logic is unchanged since its first release.
