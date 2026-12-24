# Proposal: continue the 0.3.0-beta.1 release after the candidate advanced

## Why

The release Change `beta-1-0-3-0-release` was archived at `5de3f71d4` on accepted dev
`1a72e6303`, and the lane's proposal ref on GitHub is at that same commit. Before its proof and
landing, `candidate/dev` advanced to `403dbbd9a` (22 commits, four more archived Changes:
`forge-command`, `patch-added-references`, `refusals-name-their-cause` and `repair-plan-counts`).
The repository-governance specification requires the archive to stay as historical evidence, a
new official Change bound as the continuation, and an ordinary merge whose head keeps the
recorded proposal tip `5de3f71d4` and the candidate history as ancestors; a rebase or ref rewrite
loses the proposal tip. This Change is that continuation.

## What Changes

- Merge `candidate/dev` (`403dbbd9a`) into the lane with `ethos lane refresh-base --strategy
  merge`, keeping `5de3f71d4` as the first parent.
- Merge the entries of the four newly archived Changes, already carried by `candidate/dev`'s
  `[Unreleased]`, into the `0.3.0-beta.1` section of `CHANGELOG.md`.
- Update the `upgrade-from` line of the `0.3.0-beta.1` entry to the read at the merged head: 17
  subjects pin 0.2.0, none unlisted, none unread, none unrecorded.
- Name in this Change's `design.md` the refreshed census: `v0.2.0..403dbbd9a` is 76 commits with
  thirteen archived Changes, and `defects/` holds 104 entries at the base (103 in the lane after
  the one repaired entry is deleted).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A continuation of a release entry changes no requirement, so `.openspec.yaml` sets
`skip_specs: true`.

## Impact

The merge commit, `CHANGELOG.md` and `openspec/changes/release-entry-refresh/`. The archived
release Change, `VERSION`, `.ethos/release.toml` and `defects/` stay as archived.
