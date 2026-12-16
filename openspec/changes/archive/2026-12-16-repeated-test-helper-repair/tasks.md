# Tasks

## 1. One home for each repeated test body

- [x] 1.1 Add `CASE_TARGET` and the shared takeover helper to `tests/support/lifecycle_cases.py`,
      beside `takeover_request`. Completion: the module defines the constant once. Done: it is
      `CASE_TARGET`, defined once at the module head.
- [x] 1.2 Add the store-failure helper to the same module: one function that raises
      `sqlite3.OperationalError` with the path-carrying message. Completion: the module defines it
      once and no other test file does. Done: it is `refuse_store_write`, defined once.
- [x] 1.3 Point `test_lease_storage.py` and `test_takeover_binding_boundaries.py` at the shared
      takeover helper, and drop their local copies. Completion: neither defines `_takeover`.
      Done: both import `case_takeover` and `CASE_TARGET`.
- [x] 1.4 Point `test_reacquisition.py` and `test_rebind.py` at the shared store-failure helper, and
      drop their local copies. Completion: neither defines a raising substitute.
      Done: both pass `refuse_store_write` to `monkeypatch.setattr`.

## 2. Acceptance

- [x] 2.1 `pytest tests/architecture/test_parallel_implementations.py` passes. This is the check
      the four files above failed on the lane head `f2cb5b44f` with 1 failed, 3 passed.
      Done: 4 passed in 8.26 s (16:40:09, rerun at this tree, 2026-12-15).
- [x] 2.2 The four affected units pass with their assertions unchanged:
      `test_takeover_binding_boundaries.py`, `test_lease_storage.py`, `test_rebind.py` and
      `test_reacquisition.py`. Done: 98 passed in 86.90 s.
