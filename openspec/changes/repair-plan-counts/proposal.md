# Proposal

## Why

The preview of `ethos lane repair-paradigm` is bounded like every result. When its plan is larger
than the bound, the edits move to a file, and what stays on the screen is the state `planned`
beside an empty list of actions. Two readers took that for "nothing to repair" on 2026-12-23 and
2026-12-24; the plans held 125 and 65 edits.

## What Changes

- The result's summary states how many edits are planned, how many gaps they repair and how many
  gaps are left to judgment. A summary is never moved out of a bounded result.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the repair preview states the size of its plan.

## Impact

`src/ethos/application/lane/repair.py`, its test and `CHANGELOG.md`. Not breaking: the summary of
this command was empty before.
