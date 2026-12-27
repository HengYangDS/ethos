# Proposal: release head of 0.3.0-beta.3

## Why

Owner, 2026-12-27 19:54 (relayed by 仓库统计): `ethos publish --rebuild` of 数据部门工作守则 was
blocked at `refs/tags/v7.0.6`, because a re-created tag bound by a re-tag receipt or an applied
rebuild was judged under today's CHANGELOG heading grammar. Change
`rebuild-tag-original-qualification` repairs that refusal and is accepted. Under the owner's
standing rule R-68 every governed repository's pin moves to a new ETHOS release as soon as the
release exists, so the accepted fixes need a published release.

`dev` still carries `VERSION` 0.3.0-beta.2. An accepted requirement binds a release tag to the
`VERSION` of its tree, so the release needs its own Change before it can be tagged. The Changes
archived since `v0.3.0-beta.2` (2026-12-27) are `supply-latest-stable-pins`,
`budget-review-0-3-0-beta-1`, `docs-index-ceiling-text`, `release-tag-parameter-removal` and
`rebuild-tag-original-qualification`. The next numbered prerelease of the 0.3.0 line is
`0.3.0-beta.3`.

## What Changes

- `VERSION` moves to `0.3.0-beta.3`.
- `[Unreleased]` becomes the `0.3.0-beta.3` entry, dated 2026-12-28, the tag's day, completed from
  the census of the five Changes archived since `v0.3.0-beta.2` and of `src/`, `system/` and
  `docs/reference/`: every observable change gets its line, and the entry names the journeys the
  target does not qualify and the releases it upgrades from.
- `.ethos/release.toml` records `[release.upgrade_from]` as `ethos lane upgrade-from` derives it
  after the commit that moves `VERSION`.
- Under `defects/`, the one entry whose repair ships in this release
  (`rebuild-tag-judged-under-todays-changelog-grammar`) is deleted and named in the CHANGELOG
  entry.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md`, `.ethos/release.toml`, the deleted defect entry
`rebuild-tag-judged-under-todays-changelog-grammar` and
`openspec/changes/beta-3-0-3-0-release/`. No gate row and no requirement.
