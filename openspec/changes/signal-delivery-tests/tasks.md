## 1. Deliver each test's interrupt to the main thread

- [x] 1.1 `tests/support/subprocesses.py` gains `interrupt_main(signum)`; the six
      process-directed self-signals in `tests/unit/adapters/test_process.py` and the two in
      `tests/unit/ci/delivery/test_acceptance.py` call it, and `git grep` finds no
      `os.kill(os.getpid()` left in `tests`, `src` or `tools`.
- [x] 1.2 The launcher in `test_nested_scope_cancels_all_registered_groups_with_one_budget`
      (`tests/unit/adapters/process/test_capture.py`) waits on its pool with a 0.05 s bounded poll
      before reading the results.

## 2. Prove the tests

- [x] 2.1 The three modules pass on the lane's own interpreter (87 passed), and the nested test
      passes when its launcher receives the interrupt on a pool thread (local probe: polling passed
      in 1.18 s; the former blocking launcher failed in 61.69 s).
- [x] 2.2 `openspec validate --all --strict` and the lane's formatter report no gap for this Change.

## Workflow follow-up

- Archive this Change at the implementation head, run the full proof at the archived head in one
  host ticket, and land it to `dev`.
