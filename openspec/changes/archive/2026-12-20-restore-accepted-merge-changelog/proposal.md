# Proposal

## Why

The lane `work/20261220-restore-accepted-ref` stands on base `0.2.0-beta.17`, and `dev` has since
added `chore(openspec): archive gate-key-listing` (`7c1c5d992`), which inserts a `### Fixed` entry
under `[Unreleased]` in `CHANGELOG.md`. Refreshing the lane onto that base merges two insertions at
the same place in `CHANGELOG.md`, and the merge refresh admits an authored resolution only while an
active Change covers the resolved path.

## What Changes

- Resolve the `CHANGELOG.md` conflict of the refresh onto `dev` by keeping both `### Fixed` entries
  under `[Unreleased]`: the lane's `ethos lane restore-accepted` entry and the candidate's gate
  input-key entry.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The change resolves a merge conflict in the changelog only.

## Impact

- One file, `CHANGELOG.md`. No code, contract or specification changes.
