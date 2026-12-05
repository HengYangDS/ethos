# Design

## Context

`tests/architecture/test_decision_density.py` compares each product function's measured decision
count against `tests/fixtures/decision-density-baseline.json`. The baseline holds exact counts, so
a function that shrinks is a departure just as one that grows is; the pin is the record of the
measured value, not a ceiling.

The Change `release-unchanged-result` removed a guard from
`src/ethos/adapters/mutation/accepted/release.py::promote_release`, taking it from 34 to 33, and
its archive left the pin at 34. The full proof on `f4a7e7b03` failed on exactly that difference and
nothing else.

## Goals / Non-Goals

Goal: record `promote_release`'s measured decision density so the architecture test reads the
product as it is.

Non-goals: no product code, no change to the density rule or its exact-count semantics.

## Decisions

Record the measured value: pin `promote_release` at 33.

Rejected alternatives:

- **A ceiling instead of an exact pin.** That would hide a later growth from 33 to 34, which is the
  direction the rule exists to catch.
- **Restoring the guard.** The guard was the defect; the function's smaller count is the correct
  outcome of removing it.

## Risks / Trade-offs

The fixture is the only record of this function's density. A later change that alters the function
must update the pin in the same landing, as this one does.
