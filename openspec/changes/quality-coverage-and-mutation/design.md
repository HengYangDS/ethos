# Design

## Context

Owner G-20 and C-45 (2026-12-25); audit `quality-gate-audit-20261225.md`. Priority (3),
draft only.

## Goals / Non-Goals

Goals: measure ETHOS coverage, set the threshold to `max(measured, 95)`, expand mutation into
the proof with an explicit break threshold. Non-goals: changing the test framework or markers.

## Measured readings

- ETHOS total coverage: not measured. Coverage data files in the lane worktree reference
  another worktree's source paths, so `coverage report` cannot read a total. A fresh full
  pytest with coverage is needed (heavy; through host admission).
- `pytest.toml` has `fail_under = 95` with branch coverage; the proof passes
  `--cov-branch` and `--cov-report=xml` with no `-m` marker filter.
- mutmut runs only on `src/ethos/contracts/verdict.py` and is not in a gate.

## Decisions

- Take the measured value as the baseline and set the threshold to `max(measured, 95)`:
  below 95 keep 95 and add tests; never lower the threshold from the current 95.
- Mutation break target: mutmut has its own failure threshold; for Stryker, whose
  default `break = null` does not block, the repository declares a non-null break score
  in `.config/checks/stryker/`.
- Mutation expansion is measured by surviving mutants per module; the gate refuses only
  after the baseline is clean.

## Preconditions

- Coverage measurement goes through host admission as heavy work.
- Budget: DR-0010/DR-0047/DR-0054 review before implementation.
- Release window: after `v0.3.0-beta.1`.

## Risks / Trade-offs

- Reaching 95 if the measured value is below it, and raising mutation thresholds, add
  test lines against a test budget with 393 free lines; the DR-0010 review decides the
  order.
