## 1. Reach the caller's cancellation within a bound

- [x] 1.1 The gate pool's wait carries a 0.25 s poll bound, and a regression test interrupts a
      gate thread while gates run and records the caller's own-thread handling time.

## 2. Prove the change

- [x] 2.1 The regression fails on the unbounded wait (2.17–2.18 s, three runs) and passes on the
      bounded one (three runs), and `tests/unit/gates/test_parallel_proof.py` passes (153 tests).
- [x] 2.2 `openspec validate --all --strict` and the lane's formatter report no gap for this Change.

## Workflow follow-up

- Archive this Change at the implementation head, run the full proof at the archived head in one
  host ticket, and land it to `dev`.
