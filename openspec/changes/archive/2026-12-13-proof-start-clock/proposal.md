# Proposal

## Why

Two cases in `tests/unit/application/test_proof_start.py` judge a fixed Lease against the real
clock. Their Lease ends at 2026-12-14T01:00Z, a day after the file's fixed `_NOW`, and both call
`full_proof_start` without `now=_NOW`, so once the real time plus the proof's three-hour horizon
passed that end, the start added a `work_lane_lease_ends_inside_proof` note the cases do not
expect. Every full proof started after 2026-12-13T22:00Z fails `unit-architecture`, and
`generated-artifacts` with it as its dependent: GitHub's run 49173144591 of dev `ee1b6b647` failed
this way while the same commit's local proof, started earlier, passed.

## What Changes

- The two calls pass the file's fixed `now=_NOW`, as every other call in the file does, so the
  cases read the same clock as the Lease they build.
- No product code, declared parameter or contract changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the observable behaviour under test is unchanged, so the Change carries no spec delta.

## Impact

`tests/unit/application/test_proof_start.py` only. The suite holds no other fixed date in the
coming days: a search of `tests/` for literal dates from 2026-12-13 on finds this file's `_NOW`
alone. Out of scope: a check that refuses a test reading the real clock against a fixed date; no
second instance was found.
