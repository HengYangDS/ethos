# Proposal

## Why

Merge request !16 proposes `proposal/20261220-restore-accepted-ref` for `dev`. The proposal branch
already merged the candidate at `2dca279f2`, and the candidate has since advanced to `1d9326c15`
with the archived `redundancy-cleanup` Change. The proof admits one candidate base, so a Work Lane
whose history lacks the current candidate cannot land; the proposal must integrate `1d9326c15`
before it can be proven and published again.

## What Changes

- Record the integration of the candidate `1d9326c15` into the proposal as an explicit Change: a
  native merge commit whose parents are `735acb687` and `1d9326c15`.
- Archive this Change after the merge, so the proposal carries no active Change of the
  integration afterward.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The candidate changes product code, tests and its own archive only; no requirement text of
the specification changes in this integration.

## Impact

- The proposal history gains one merge commit and one small archived Change directory.
- No conflict is expected: the candidate touches none of the files the proposal changed.
- No new product code, test or behavior is authored here.
