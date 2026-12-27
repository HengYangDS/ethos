---
title: "The `lane format --paths` option accepts one path per call"
state: "closed"
since: "v0.3.0-beta.1"
workaround: >-
  Call `ethos lane format` once for each path, or pass a directory.
---

`ethos lane format --paths` takes a single path; passing two paths is refused with `usage_refused`
("Unused Tokens"), so formatting several files costs one call each.

Reported by di-effect on 2026-12-27 (evidence
`build/evidence/retrospective/2026-12-27-deep-retrospective.md` Part 1 and Part 2).

Closed on 2026-12-28 by Change `di-effect-feedback-fixes`: a tuple-valued option consumes several
values in one occurrence (`consume_multiple` in the CLI parameter builder), so `ethos lane format
--paths a b` formats both paths as `--paths a --paths b` does.
