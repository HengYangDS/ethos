# Proposal

## Why

The full proof on `f4a7e7b03` failed `tests/architecture/test_decision_density.py`: the guard that
the Change `release-unchanged-result` removed shrank `promote_release` from 34 decision points to
33, and the archive left `tests/fixtures/decision-density-baseline.json` pinning the old count.
The baseline records an exact measured value, so a function that shrinks must lower its pin in the
same landing.

## What Changes

- `tests/fixtures/decision-density-baseline.json` records
  `src/ethos/adapters/mutation/accepted/release.py::promote_release` at 33, its measured value.

## Capabilities

### New Capabilities

None. No product behavior or requirement changes.

### Modified Capabilities

None. The fix records the density the product already has.

## Impact

One test fixture. No product code, no specification delta, no dependency.
