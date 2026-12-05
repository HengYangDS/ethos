# Proposal

## Why

Two full proofs on `04c673c8f` (2026-12-05 12:11 and 12:28 UTC) failed on the same two tests and
nothing else in the unit suite: `tests/unit/adapters/process/test_capture.py::test_nested_scope_
cancels_all_registered_groups_with_one_budget` and `::test_cancellation_reaches_native_nox_pytest_
worker`, each with `TimeoutError: timed out` while waiting for a cancelled child's socket to reach
end-of-file. The same two tests pass three of three serial runs at 2.5 s.

Both tests wait for that end-of-file with a literal two-second socket bound
(`connection.settimeout(2)`, `tests/support/subprocesses.py:45` and
`tests/unit/adapters/process/test_capture.py:357`), while the listener in the same helper uses the
declared tool deadline, `seconds("tool")`. On a loaded host — the proof runs twelve pytest workers
with coverage — the killed child's socket can close after two seconds, and the assertion fails
although the product killed the child. The literal is also a value with an owning source typed a
second time (the owner's Q6 instruction).

## What Changes

- Both accepted connections take their bound from `seconds("tool")`, the same owner the listener
  already reads, so one value bounds the handshake and the end-of-file wait.
- Nothing in the product changes: the cancellation path is the same, and a child that truly
  survives still fails the assertion, now bounded by the declared deadline and by each test's
  pytest timeout.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This Change touches tests and their one support helper only; it declares `skip_specs`.

## Impact

- Tests: `tests/support/subprocesses.py`, `tests/unit/adapters/process/test_capture.py`.
- Defect record: `defects/cancellation-test-socket-bound-too-tight.md`.
- Every lane's full proof on a loaded host, which the two tests can block at `unit-architecture`.
