---
title: "An index README at its line ceiling has no official way to grow"
state: "open"
since: "v0.3.0-beta.1"
workaround: >-
  Merge introductory prose by hand to stay under the ceiling, or move entries out of the index.
---

An index README whose non-blank line count is at the `size.index_nonblank_lines` ceiling (100
lines) refuses the next entry with `docs_index_too_long:<path>:<count>><ceiling>`
(`src/ethos/repository/registry/docs/health.py`). The repository has no official way to raise the
ceiling or to generate the index, so every added decision record risks the refusal and the only
repair is editing the prose by hand. The documentation side of this item belongs to 契约文档.

Reported by di-effect on 2026-12-27 (evidence
`build/evidence/retrospective/2026-12-27-deep-retrospective.md` Part 1 and Part 2).
