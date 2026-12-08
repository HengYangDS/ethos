## Why

Eight tests signal their own process with `os.kill(os.getpid(), …)` and expect the interrupt at an
exact point, and one test sends an interrupt to a launcher whose main thread waits on a thread pool
with `future.result()`. Both shapes assume the kernel hands a process-directed signal to the main
thread. It does not have to: a pytest worker and the launcher both run other threads, and when the
signal lands on one of them the main thread either passes the point first or stays blocked until the
pool finishes. Seven full proofs on 2026-12-07 and 12-08 failed in this class (six on the nested
case, one on three self-signalling cases), while the same modules pass locally; earlier full proofs
on `8967f86f9` and `09c673905` passed them, so the failures are intermittent, not a defect of one tree.

## What Changes

- Every test that signals its own process sends the signal to the main thread through one test
  helper, `interrupt_main`, so Python's handler runs where the test expects it: at once when the
  test itself is on the main thread, and at the main thread's next wake-up when the test signals
  from a gate thread.
- The nested-cancellation test's launcher waits on its pool with a bounded poll, so an interrupt
  that lands on a pool thread reaches the launcher's own cancellation within one poll interval.
- No product code, declared parameter or contract changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the observable behaviour under test is unchanged, so the Change carries no spec delta.

## Impact

`tests/unit/adapters/test_process.py`, `tests/unit/ci/delivery/test_acceptance.py` and
`tests/unit/adapters/process/test_capture.py`. Out of scope: the gate runner in
`src/ethos/adapters/gates/runner.py` waits on its pool the same blocking way, so an interrupt that
lands on a gate thread reaches its main thread only when a gate completes; that product latency is
reported to the owner separately and is not changed here.
