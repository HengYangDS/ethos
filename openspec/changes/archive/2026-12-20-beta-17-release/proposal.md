# Proposal: release head of 0.2.0-beta.17

## Why

The owner chose on 2026-12-19 to cut an early prerelease (owner-words D-185 「1 提前发早期预发布
beta.17（推荐）」, 2026-12-19 05:55:46, typed in `local_d3b477c3`): once `interpreter-source-refusal`
lands, the next early prerelease ships from accepted dev as `0.2.0-beta.17`, and the frozen beta of
2026-12-26 takes the next name, `0.2.0-beta.18`, on its unchanged day and freeze rule (DR-0029,
DR-0048). `dev` still carries the version of 0.2.0-beta.16, and an accepted requirement binds a
release tag to the `VERSION` of its tree, so the release needs its own Change before it can be
tagged. The release is cut from accepted dev `d7eb0d7ff`, where `interpreter-source-refusal` landed
on 2026-12-19, and states every other change dev holds since the previous tag, as design decision 1
says.

## What Changes

- `VERSION` moves to `0.2.0-beta.17`.
- `[Unreleased]` becomes the `0.2.0-beta.17` entry, completed from the census of the Changes
  archived since the previous tag (`v0.2.0-beta.16`, 15 Changes over 193 commits) and of the
  shipped policy and configuration files: every observable change gets its line, every flagged line
  is corrected or removed, and the five lines the lanes wrote into the released beta.16 section
  move into it.
- `.ethos/release.toml` records `[release.upgrade_from]` as `ethos lane upgrade-from` derives it
  after the commit that moves `VERSION`.
- Under `defects/`, each entry whose repair ships in this release is deleted and named in the
  CHANGELOG entry; the entries still open keep their `since`.
- The frozen beta's due file moves to `0.2.0-beta.18` and the early prerelease's due file keeps the
  step list this release follows (D-185; D-169's precedent).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md`, `.ethos/release.toml`, `defects/` and
`openspec/changes/beta-17-release/`. No gate row and no requirement.

Out of scope: the lanes still open when the release is cut, and every Change landed after the
release head. If any lands between the release head and the tag, the entry is read again against
the diff from the release head to the tag's head, as step 11 of the beta.15 list requires.
