# Proposal: release head of 0.2.0-beta.14

## Why

DR-0029 names 2026-12-12 for the tag of 0.2.0-beta.14, and the repository's owner asked on
2026-12-05 for the dates to move forward, so the release is cut as soon as its conditions hold.
`dev` still carries the version of the previous release, and an accepted requirement binds a
release tag to the `VERSION` of its tree, so the release needs its own Change before it can be
tagged.

- Since the previous tag the owner settled the observer question (D-76, 「选先解耦」): ETHOS runs on
  Python 3.14 alone, a managed repository keeps the version it declares, and the observer that a
  native attempt supplies is a derived wheel declaring `Requires-Python: >=3.9`. The Change
  `observer-decoupling` carried it and is archived. What remains for this entry is the end of Python
  3.12 and 3.13 for ETHOS's own distribution, marked breaking.
- Five Changes landed since the previous tag are not stated by `[Unreleased]` (census of
  2026-12-06, two readers, `census-20261206.md`): four are archived —
  `bounded-result-keeps-native-failure`, `release-resumes-pending-worktree-sync`,
  `release-unchanged-result` and `release-tag-from-version` — and `published-release-history` is
  landed but not yet archived by the session that owns it. Two breaks are unmarked in
  `[Unreleased]`: the end of Python 3.12 and 3.13, and the tag derived from `VERSION`. Four shipped
  configuration facts are unstated.
- Five defects whose repairs have landed are still open, three of them from the four Changes above.
  `defects/proposal-ref-refused-for-merged-release-history` is closed by this lane in agreement with
  the session that landed `published-release-history` (its task 2.2).
- `supply-dompurify-3-5-1` shipped with 0.2.0-beta.13 and is not archived: two of its tasks wait for
  evidence.

## What Changes

- `VERSION` moves to `0.2.0-beta.14`.
- The `[Unreleased]` entry becomes the `0.2.0-beta.14` entry, completed from the census of
  2026-12-06 and the lane's own reading. **BREAKING**: the end of Python 3.12 and 3.13 for
  ETHOS's own distribution, stated under Removed. **BREAKING**: a release request that names no
  tag now creates the signed tag derived from `VERSION`, so a repository without a declared `v*`
  tag pattern, or whose changelog does not name the version, can no longer move a release ref
  tagless.
- `.ethos/release.toml` records `[release.upgrade_from]` derived by `ethos lane upgrade-from` after
  the `VERSION` commit, and declares `[release.rehearsal]` with `peer = "github"`.
- Under `defects/`, five entries close with `fixed_in = "v0.2.0-beta.14"`; no closed entry holds an
  empty `since`; each newly measured defect becomes an entry or is struck with its reading.
- `supply-dompurify-3-5-1` is archived with the evidence its open tasks name.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md`, `.ethos/release.toml`, `defects/`, and one archived Change. No gate row
and no product code changes: rows prepared for the next release land after the tag. Out of scope:
arming the rehearsal rule (the draft `release-rehearsal-arming` holds it) and the header form of the
known-defect entries.
