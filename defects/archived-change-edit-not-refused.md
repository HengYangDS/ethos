---
title: "An edit to an archived Change is neither refused nor reported"
state: "open"
since: "v0.2.0-beta.10"
workaround: >-
  Before landing, check that the lane's diff names no path under `openspec/changes/archive/` other
  than the archive of its own Change.
---

The accepted requirement "Pruned archived Changes stay in Git history" says that an archived Change
that stays shall not be rewritten, and the paradigm's comment on its immutable roots says that they
keep their captured bytes. No check enforces it. Every reader of the immutable roots either leaves
them out of a check (names, documents, gate composition, staged text, native inputs) or selects them
as records (redaction, the source budget, and the marker verifier, which refuses only a malformed,
unpaired or unkeyed marker line). Format selection marks an archive path `mutation_policy =
forbidden`, and the configuration gate reads that only to skip the path's format check. The prewrite
guard has no rule for the archive, and the proof's archive scope binds an archive effect to its own
paths without refusing other edits. So a lane can change the text of an archived Change and land it.
Read in the source on 2026-11-27 (`rg` over `src/ethos` for the archive path, `immutable_roots`,
`captured_roots`, `effective_record_roots`, `mutation_policy` and `HISTORICAL_SURFACE_PREFIXES`, and
over `tests`, `tools` and `.config/checks` for the archive path); not run.
