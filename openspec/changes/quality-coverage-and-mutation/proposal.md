# Proposal

## Why

G-20 (2026-12-25) and C-45: coverage and mutation are part of the quality system. The
audit found coverage `fail_under = 95` with branch, mutmut only on
`src/ethos/contracts/verdict.py` and not in a gate, and the gate efficacy ledger covering
only 6 pairs and 2 gates. ETHOS total coverage is not measured: the coverage data files in
the lane worktree point at another worktree's source paths.

## What Changes

Priority (3) of the follow-up list in `quality-dead-code-and-size`; draft only.

- Coverage: measure ETHOS's current branch coverage first (a fresh full pytest with
  coverage, heavy work through host admission). Take the measured value as the baseline
  and set the threshold to `max(measured, 95)`: if the measured value is below 95, keep
  95 and add tests to close the gap; never lower the threshold.
- Mutation: expand mutmut beyond `verdict.py` and put it in the proof as an independent
  gate (first step in `quality-gate-tightening`); consider Stryker for TypeScript
  repositories only if the research supports it. Set an explicit break threshold
  target: Stryker's default `break = null` does not block, so a repository that adopts
  it must declare a non-null break score.
- C-46: coverage and mutation are ETHOS adapters; repositories declare thresholds in
  `.config/checks/coverage/`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`quality` (coverage and mutation gates). `skip_specs: true`.

## Impact

ETHOS `.config/checks/pytest`, mutation gate, coverage policy. Precondition: measure
before setting a threshold; budget review before implementation; after
`v0.3.0-beta.1`.
