# Design

## Context

See proposal.md, Why. `full_proof_start` (`src/ethos/application/proof/start.py`) takes
`now: datetime | None = None` and reads the real clock when it is absent. The test file fixes
`_NOW = 2026-12-13T01:00Z` and builds every Lease from it; `_LONG` ends one day later.

## Goals / Non-Goals

**Goals:**

- Each case's verdict depends on its inputs only, at any date.

**Non-Goals:**

- Changing how the product reads the clock or notes a Lease.

## Decisions

### 1. Pass the fixed clock, as the file's other calls do

`test_a_preview_notes_residue_and_names_its_removal` and
`test_without_a_residue_gate_the_policy_is_not_applied` pass `now=_NOW`. Seven of the file's nine
calls already do. Alternative rejected: lengthen `_LONG`. It moves the failure to a later date
instead of removing the dependence on the date.

## Risks / Trade-offs

- [Another test reads the real clock against a fixed date] → None found in `tests/` for the coming
  days; the class is recorded in proposal.md, Impact.
