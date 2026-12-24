# Proposal: release head of 0.3.0-beta.1

## Why

The owner directed a release on 2026-12-24 09:53 (「落一个 release，让其它仓库能用上这些修复」) so
that governed repositories can select the fixes accepted since `v0.2.0`. `dev` still carries the
version of `0.2.0`, and an accepted requirement binds a release tag to the `VERSION` of its tree,
so the release needs its own Change before it can be tagged. The accepted changes since `v0.2.0`
include incompatible ones — `ethos hook retire-supply` loses `--release-absent` and
`--grace-days`, `ethos hook install` no longer removes `ethos-runtime-python` nor reports
`legacy_runtime_locator`, a Lease table of the first shape is no longer migrated, and a version 2
runtime manifest no longer names its source — so the distribution specification selects the 0.3.0
line, reached through numbered prereleases. `dev` is accepted at `1a72e6303`, where every Change
archived since `v0.2.0` has landed; the first numbered prerelease of the line is `0.3.0-beta.1`.

## What Changes

- `VERSION` moves to `0.3.0-beta.1`.
- `[Unreleased]` becomes the `0.3.0-beta.1` entry, dated 2026-12-24, the tag's day, completed from
  the census of the Changes archived since the previous tag (`v0.2.0`, nine Changes:
  `budget-recheck-0-2-0`, `format-gates-cost`, `hosted-unacquired-jobs`, `proof-reuse-existing`,
  `rebuild-message-items`, `refusals-name-their-repair`, `retire-one-time-migrations`,
  `returned-records-report` and `review-remaining-defects`) and of the shipped policy and
  configuration files: every observable change gets its line, each incompatibility names its
  migration, and the entry names the journeys the target does not qualify.
- `.ethos/release.toml` records `[release.upgrade_from]` as `ethos lane upgrade-from` derives it
  after the commit that moves `VERSION`.
- Under `defects/`, each entry whose repair ships in this release is deleted and named in the
  CHANGELOG entry; the entries still open keep their `since`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md`, `.ethos/release.toml` and
`openspec/changes/beta-1-0-3-0-release/`. No gate row and no requirement.
