---
title: >-
  In a loose list the Markdown list rule removes the blank line that Prettier writes before a fenced
  code block, so no layout passes both
state: "open"
since: "v0.2.0-beta.10"
workaround: >-
  Move the code block out of the list, or keep the list tight with no blank line inside or between
  its items.
---

Inside a list item the rule wants a block that follows the paragraph introducing it to follow
directly (`src/ethos/repository/paradigm/markdown_spacing.py`, the module docstring and
`_item_separators`), and `canonical_spacing`, which `source-format` applies after Prettier, removes
a blank line there. Prettier 3.10.2 (`proseWrap = "preserve"`, `printWidth = 100`) writes that
blank line before a fenced code block when the item or the list is loose: run on 2026-12-13 with
the release lane's own Prettier, a fence right after its paragraph was left alone in a tight list,
and Prettier inserted the blank line in a list with blank lines between items and in an item that
holds a later paragraph. A fenced block can interrupt a paragraph, so the rendering is the same
either way; the two tools simply refuse each other's output. A repository whose own `formatting`
gate runs plain Prettier then fails either that gate or `markdown-lint` and `source-format`: the
session 项目分析与优化 met it on 2026-12-13 in the rethinking-work lane
`20261212-superseded-note-form` (its evidence `build/evidence/superseded-note-form/commit-1.log` and
`commit-1b.log`, reported by that session and not re-read here).

The shared spacing rule states the same clause ("a nested list, code block or quote follows the
paragraph that introduces it directly") beside "native formatter output defines the canonical
layout"; for a loose item the two parts disagree. The rule's logic is unchanged since its first
release, v0.2.0-beta.10. The related entry `markdown-list-fix-joins-block-to-paragraph` covers the
blocks that cannot interrupt a paragraph.
