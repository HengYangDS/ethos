## Context

A process-directed signal (`kill(getpid())`, `killpg`) is delivered to any thread that does not
block it. POSIX makes `kill()` to oneself synchronous only when no other thread has the signal
unblocked; a pytest-xdist worker runs execnet's receiver thread, and the nested test's launcher runs
three pool threads. CPython runs every Python signal handler in the main thread, but a main thread
blocked in `future.result()` is not woken by a signal another thread received.

Measured on this host (Python 3.14.10): with SIGINT delivered by `pthread_kill` to a pool thread, a
main thread blocked in `future.result()` saw the `KeyboardInterrupt` after 5.01 s, when the pool
thread finished; a main thread polling with `wait(timeout=0.05)` saw it after 0.21 s (0.20 s of that
is the probe's own delay). In the failing proofs the launcher's log held only `start`: it was killed
at the enclosing one-second grace while still blocked, and the groups it owned outlived it.

## Goals / Non-Goals

**Goals**

- A test that needs an interrupt at an exact point gets it on the thread that asked for it.
- The nested-cancellation test keeps its subject, one enclosing budget across nested groups, and
  stops depending on which launcher thread the kernel picks.

**Non-Goals**

- Changing how the product waits on its own pools; that is reported separately.
- Changing any cancellation budget or declared parameter.

## Decisions

- One test helper, `tests/support/subprocesses.py` `interrupt_main(signum)`, delivers a signal to the
  main thread with `signal.pthread_kill(threading.main_thread().ident, signum)`, and all eight
  `os.kill(os.getpid(), …)` sites call it. From the main thread it is synchronous, as `raise()` is;
  from a worker thread it still reaches the main thread, which is what the `gate-cancel` case models:
  an external interrupt arriving while a gate thread works.
- `signal.raise_signal` was tried first and rejected by the tests themselves: it keeps the signal on
  the calling thread, so the three `gate-cancel` cases, which signal from a gate thread, fell back to
  their two-second rescue timer. The helper serves both callers with one rule.
- The launcher waits with `concurrent.futures.wait(futures, timeout=0.05)` until all are done, then
  reads each result. An interrupt that a pool thread received sets the main thread's pending-signal
  flag, and the next wake-up raises it inside `command_scope`, which cancels every registered group.
  Falsified locally by forcing the interrupt onto a pool thread (the launcher's main thread blocks
  SIGINT after submitting): the polling launcher passed in 1.18 s, and the former blocking launcher
  failed in 61.69 s with the proofs' own `TimeoutError`.
- Rejected: blocking SIGINT in the pool threads. Children spawned from those threads would inherit
  the blocked mask, which changes what the test's children receive.
- Rejected: raising the test's socket bound or the cancellation budget. Three proofs with three
  budgets failed identically; the wait never ended because the launcher was blocked.

## Risks / Trade-offs

- The helper no longer lets the kernel choose the receiving thread. None of these tests is about
  that choice; each names an exact boundary in the process adapter, or an interrupt that the main
  thread must handle.
- A poll interval adds at most 50 ms to the launcher's reaction, inside the enclosing one-second
  grace the test exercises.
