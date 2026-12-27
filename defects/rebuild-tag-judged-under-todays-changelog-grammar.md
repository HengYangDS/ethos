---
title: >-
  A rebuilt release tag is refused under today's CHANGELOG grammar
state: "open"
since: "v0.3.0-beta.2"
workaround: >-
  None inside ETHOS: `publish --rebuild` stops at the first re-created tag whose CHANGELOG does
  not match today's heading grammar, after the tags before it were already pushed. Wait for a
  runtime with the fix before continuing the rebuild.
---

`ethos publish --rebuild` refuses a re-created release tag with
`release_changelog_heading_invalid:Unreleased:<peer>:refs/tags/<tag>` when the tag commit's
CHANGELOG heading does not match today's `changelog_heading` grammar. For every `refs/tags/`
target `publication_source_baseline` (`src/ethos/adapters/repo/release_publication.py:84`) calls
`release_tag_policy(repo, proof_head, tag)` after `accepted_release_source`, even when
`accepted_release_source` qualified the tag through `mapped_release_provenance` from its
original release record. `release_tag_policy` (`src/ethos/adapters/repo/release.py:156`) then
validates the CHANGELOG at the rebuilt tag commit under the current paradigm, so a historical
tag cut under an older heading grammar can never publish; the
`commit_range_trusted_baseline_required` and `proof_not_proven` gaps reported beside it follow
from the same refusal. The requirement "A re-created release tag publishes on its original
qualification" says a re-created tag bound by a
re-tag receipt or an applied rebuild publishes on the proof its original record embeds, never
under today's CHANGELOG grammar.

Measured on 数据部门工作守则 on 2026-12-27 (host ticket 67361): 29 tags v4.0.0 to v7.0.5 were
pushed, and v7.0.6 refused on both peers; its CHANGELOG and those of v7.0.6 to v7.0.12 open with
`## Unreleased` (no brackets), while v7.0.5 and earlier and v8.0.0 and later use
`## [Unreleased]`. The rebuild leaves the CHANGELOG unchanged.
