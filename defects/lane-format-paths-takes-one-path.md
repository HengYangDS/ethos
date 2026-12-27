---
title: "The `lane format --paths` option accepts one path per call"
state: "open"
since: "v0.3.0-beta.1"
workaround: >-
  Call `ethos lane format` once for each path, or pass a directory.
---

`ethos lane format --paths` takes a single path; passing two paths is refused with `usage_refused`
("Unused Tokens"), so formatting several files costs one call each.

Reported by di-effect on 2026-12-27 (evidence
`build/evidence/retrospective/2026-12-27-deep-retrospective.md` Part 1 and Part 2).
