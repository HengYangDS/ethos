# Proposal

## Why

Merge request !16 proposes `proposal/20261220-restore-accepted-ref` for `dev`. The proposal head
`1e37901c5` was merged from the candidate at `10b752edb`, and `dev` has since advanced to
`2dca279f2` with the archived `git-signal-outcome` and `screen-surface-ethos` Changes. Both sides
append to the same two places that Git cannot merge alone: the `[Unreleased]` section of
`CHANGELOG.md` and the tail of `openspec/specs/repository-governance/spec.md`. Every Change of the
proposal is already archived, so no active Change owns the reconciliation.

## What Changes

- Record the integration of `dev` into the proposal as an explicit Change: a native merge commit
  whose parents are `1e37901c5` and `2dca279f2`, with both additive hunk sets kept in
  `CHANGELOG.md` and `openspec/specs/repository-governance/spec.md`.
- Archive this Change after the merge, so the proposal carries no active Change of the
  integration afterward.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The reconciliation keeps both already-accepted requirements side by side; no requirement
text changes.

## Impact

- `CHANGELOG.md`: the `[Unreleased]` entries of both sides stay, in the existing subsections.
- `openspec/specs/repository-governance/spec.md`: the requirement for a recorded accepted restore
  and the requirement for a signalled Git both stay.
- This Change directory, archived in the same proposal. No product code, test or behavior changes.
