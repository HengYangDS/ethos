---
title: "During template drift in a Change artifact, a prewrite calls every other path uncovered"
state: "open"
since: "v0.2.0-beta.11"
workaround: >-
  Write only the paths that the answer authorizes, restore the artifact's headings, and ask again.
---

While an artifact of a Change has template drift, a prewrite calls every path but that artifact's
own uncovered, `openspec_material_path_uncovered:<path>`, and points to `ethos status --json`. Write
only the paths that the answer authorizes, restore the artifact's headings, and ask again.

Measured again 2026-12-14 at 20:53 local by one governed repository's session under 0.2.0-beta.14,
and read in this product's code at the accepted head `6903eb095`: `ethos lane prewrite` answered
`openspec_material_path_uncovered:<dir>` for a Change whose `proposal.md` lacked `Capabilities`,
while `ethos status` on the same head already named
`openspec_template_heading_missing:<change>:proposal:Capabilities`. The writer repaired the
coverage, asked again, and was told about the heading then.

Repaired in the Change `refusal-repairs`, not yet released: for each uncovered path inside an active
Change, the prewrite scope report appends that Change's template-heading names, read from
`openspec/template_conformance.py`, beside the coverage gap, so a writer repairs both in one pass.
The regression is in `tests/unit/admission/current/test_template_repair.py`.
