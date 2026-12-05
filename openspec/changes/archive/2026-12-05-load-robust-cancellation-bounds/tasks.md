# Tasks

## 1. The bound

- [x] 1.1 Read the accepted connection's end-of-file wait from `seconds("tool")` in both places
      (`tests/support/subprocesses.py`, `tests/unit/adapters/process/test_capture.py`), so the
      helper's listener and its connection share one declared bound. Done when neither file holds
      a literal socket bound and `ruff check` passes on both.
- [x] 1.2 Record the defect in `defects/cancellation-test-socket-bound-too-tight.md` with its two
      proof readings and the serial runs that passed. Done when the entry is tracked and Prettier
      accepts it.
- [x] 1.3 Run the two tests serially and the `tests/unit/adapters/process` module. Done when both
      pass.

## Workflow follow-up

- The next full proof's `unit-architecture` gate is the real acceptance for the load case; it runs
  on this lane's archived head with the rest of the batch.
