# Proposal: re-cut release head of 0.3.0-beta.3 on 14ab73dda

## Why

While the release head `ddee07c7d` was being qualified on both Forges, Change
`change-scope-gates-followup` landed at 05:43 and moved the accepted `dev` and `main` to
`14ab73dda`. The accepted release mirror policy `accepted_ff` requires the release head to equal
the accepted `main` head, and the release entry must state every observable change since
`v0.3.0-beta.2`, so the signed tag `v0.3.0-beta.3` cannot be created on `ddee07c7d`. On 2026-12-28
06:31 统筹规划 set the release head at `14ab73dda` and froze `dev` and `main` until the tag exists.

## What Changes

- `CHANGELOG.md`: the `0.3.0-beta.3` entry gains one Fixed line for the repair
  `change-scope-gates-followup` ships, and its defect-count sentence changes from 107 to 111
  entries, the four entries that Change adds.
- `[release.upgrade_from]` stays as recorded in the earlier release commit; the command
  `ethos lane upgrade-from` is run again at the new head and the entry's counts are corrected if
  they moved.
- `VERSION` stays `0.3.0-beta.3`; the release entry keeps its date, 2026-12-28.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`CHANGELOG.md`, the counts sentence, and `openspec/changes/beta-3-0-3-0-release-2/`. No code, no
gate row, no requirement and no change to `.ethos/release.toml`.
