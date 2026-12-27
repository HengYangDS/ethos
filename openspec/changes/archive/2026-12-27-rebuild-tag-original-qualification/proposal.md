# Proposal

## Why

Owner, 2026-12-27 19:54 (relayed by 仓库统计): `ethos publish --rebuild` of 数据部门工作守则 is
blocked at `refs/tags/v7.0.6`. For every tag target `publication_source_baseline`
(`src/ethos/adapters/repo/release_publication.py:84`) calls `release_tag_policy`, which checks the
tag commit's CHANGELOG under today's `changelog_heading` grammar. The historical tags v7.0.6 to
v7.0.12 were cut while the heading was `## Unreleased`, and a rebuild keeps their CHANGELOG
unchanged, so publication refuses with `release_changelog_heading_invalid:Unreleased`.

The accepted requirement "A re-created release tag publishes on its original qualification" (as
the active Change `history-rebuild-publish` modifies it) says a re-created tag bound by a re-tag
receipt or an applied rebuild publishes on the proof its original release record embeds, never
under today's CHANGELOG grammar.

## What Changes

- `accepted_release_source` (`src/ethos/adapters/repo/release.py`) reports `recreated_tag: true`
  when the tag's provenance came from `mapped_release_provenance` (a re-tag receipt or an applied
  rebuild's pairs).
- `publication_source_baseline` calls `release_tag_policy` for a tag target only when the tag is
  not a re-created tag; an unbound tag keeps today's policy.
- A regression test in `tests/unit/cli/land/publication/test_rebuilt.py`: a rebuilt tag publishes
  while today's CHANGELOG grammar rejects the tag commit's CHANGELOG.
- Defect entry `defects/rebuild-tag-judged-under-todays-changelog-grammar.md`.
- No requirement changes here: the requirement is the active Change
  `history-rebuild-publish`'s modified text, so `skip_specs: true` applies.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None.

## Impact

- `src/ethos/adapters/repo/release.py`, `src/ethos/adapters/repo/release_publication.py`.
- `tests/unit/cli/land/publication/test_rebuilt.py`.
- `defects/`.
- No CLI change: `publish --rebuild` continues from the first tag the peers lack.
