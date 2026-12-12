# Proposal: release head of 0.2.0-beta.15

## Why

The repository's owner chose on 2026-12-11 a repair release named 0.2.0-beta.15, with the freeze
release renamed 0.2.0-beta.16 on its unchanged day (owner-words D-105). `dev` still carries the
version of 0.2.0-beta.14, and an accepted requirement binds a release tag to the `VERSION` of its
tree, so the release needs its own Change before it can be tagged. The release was to be cut on
2026-12-12; it moved a day because the published `dev` (`6abe2b33f`) was red on both Forges until
the repair `starter-formation-interpreter` landed as `8d84dd54d` on 2026-12-13.

An independent reader compared `[Unreleased]` with the 41 Changes archived since the previous tag
and the shipped policy files (census of 2026-12-13, at `dev` `95e88ea5a`). Ten observable changes
have no line, nine lines need correcting, and one line of this release stands under
`[0.2.0-beta.13]`, which never shipped it. Three known-defect entries are closed, and the rule that
landed in this release deletes them in the release that ships their repairs.

## What Changes

- `VERSION` moves to `0.2.0-beta.15`.
- `[Unreleased]` becomes the `0.2.0-beta.15` entry, completed from the census: nine of the ten
  missing changes are stated (an interrupt reaching a running proof, a foreign descriptor no longer
  deferring reclamation, a failed gate's own message in the cause record, the detail of an
  unproven quality obligation, the README index ceiling as a parameter, the two new `bound` fields,
  the formed starter's version and lock, the raised runtime dependency floors and the `css-what`
  advisory override), and the tenth, the adopters' CI model pin, leaves with its revert (design
  decision 7). The nine flagged lines are corrected, and the peer-history line moves from
  `[0.2.0-beta.13]`, where a commit after that tag wrote it, to this entry.
- **BREAKING** is marked on two Removed lines: the agent-guidance payload no longer carries
  `sections`, as its own Change states, and the docs registry result no longer carries
  `unindexed_plans`.
- The publication step of the GitHub release build passes `--version-file VERSION` to the asset
  assembler, which no longer accepts `--tag`; on `dev` the step passed neither option, so a tagged
  release could not publish (design decision 6).
- The CI model that adopters render their workflows from keeps the `jdx/mise-action` pin of
  0.2.0-beta.14 (design decision 7).
- `.ethos/release.toml` records `[release.upgrade_from]` as `ethos lane upgrade-from` derives it
  after the commit that moves `VERSION`.
- Under `defects/`, the three closed entries are deleted and named in the entry; the entries still
  open keep their `since`; candidates recorded since the previous tag either become entries or are
  struck with their reading.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md`, `.ethos/release.toml` and `defects/`; the asset assembler
`tools/ci/delivery/release_assets.py`, the pipeline declaration `.config/ci/pipeline.cue` with its
projection `.github/workflows/ci.yml`, and one test; and one line of the shipped CI model
`.config/ci/verification.cue`, back to its 0.2.0-beta.14 bytes. No gate row and no requirement.
Out of scope: `full-proof-readiness`, which has not landed and whose session asked that the release
be cut without it; dispatching a release rehearsal (`release-rehearsal-arming` holds that rule).
