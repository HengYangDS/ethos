# Proposal: release head of 0.2.0-beta.18

## Why

When the owner cut `0.2.0-beta.17` early on 2026-12-19 (owner-words D-185), the frozen beta took
the next name, `0.2.0-beta.18`, on DR-0048's day of 2026-12-26 and freeze rule (DR-0029). `dev`
still carries the version of 0.2.0-beta.17, and an accepted requirement binds a release tag to the
`VERSION` of its tree, so the release needs its own Change before it can be tagged. The owner named
this session the release lead on 2026-12-21 (D-190), asked it to start now rather than wait
(D-192, 08:10:17 「为什么要等，现在就可以做」), and then moved the tag day to the day the chain is
accepted (10:10:43 「为什么保持原日期？越快越好啊」). The release is cut from accepted dev
`2dca279f2`, where the four Changes archived since `v0.2.0-beta.17` have landed, and states every
other change dev holds since the previous tag, as design decision 1 says.

## What Changes

- `VERSION` moves to `0.2.0-beta.18`.
- `[Unreleased]` becomes the `0.2.0-beta.18` entry, dated 2026-12-22, the tag's day, completed
  from the census of
  the Changes archived since the previous tag (`v0.2.0-beta.17`, four Changes over 39 commits, 37
  non-merge) and of the shipped policy and configuration files: every observable change gets its
  line, and every flagged line is corrected or removed with the reason in this Change.
- `.ethos/release.toml` records `[release.upgrade_from]` as `ethos lane upgrade-from` derives it
  after the commit that moves `VERSION`.
- Under `defects/`, each entry whose repair ships in this release is deleted and named in the
  CHANGELOG entry; the entries still open keep their `since`.
- `due/beta-18-release.md` keeps its header, step list and exit, with the tag day moved to
  2026-12-22, the day the acceptance chain completes (owner words of 10:10:43 and 2026-12-22
  11:07:49; design decision 3).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md`, `.ethos/release.toml`, `defects/` and
`openspec/changes/beta-18-release/`. No gate row and no requirement.

Out of scope: the lanes still open when the release is cut, and every Change landed after the
release head. If any lands between the release head and the tag, the entry is read again against
the diff from the release head to the tag's head, as step 11 of the beta.15 list requires.
