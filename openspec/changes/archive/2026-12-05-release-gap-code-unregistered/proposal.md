# Proposal

## Why

The review fix `78014bd15` (23:25) removed the guard whose
`require(..., "release_effect_evidence_missing")` was the only raise site of that gap code, and
the row that `a9f798109` had registered for it stayed in
`src/ethos/contracts/codes/gaps.toml`. The architecture test that holds the registry and the
sources to each other now fails, and the full proof on `e3a595779` blocks at `unit-architecture`
on it. The earlier proof could not show this because the density-pin failure stopped that gate
first.

## What Changes

- `src/ethos/contracts/codes/gaps.toml` no longer carries the row
  `release_effect_evidence_missing`.

## Capabilities

### New Capabilities

None. No product behavior or requirement changes.

### Modified Capabilities

None. The registry stops naming a refusal the product can no longer report.

## Impact

One row in one contract table; `tests/architecture/test_gap_registry.py` passes again. No other
module reads the code (a search for the literal finds only this row).
