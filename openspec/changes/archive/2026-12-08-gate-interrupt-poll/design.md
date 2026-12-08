## Context

`run_gate_graph` submits each ready gate to a `ThreadPoolExecutor` and, while none can be
scheduled, blocks in `concurrent.futures.wait(running, return_when=FIRST_COMPLETED)` with no
timeout. CPython runs Python signal handlers only in the main thread. When the kernel delivers a
process-directed interrupt to a gate thread, that thread's handler sets the pending flag, but the
main thread is blocked in a C wait and never returns to the interpreter until a future completes.
The quality specification requires an interrupted parallel proof caller to cancel its owned groups
before the executor joins its workers; the wait is what delays that requirement.

Measured on this host (Python 3.14.10), four six-second gates, SIGINT sent to a pool thread:
unbounded wait saw it after 5.50 s; the same loop with a bounded wait saw it after 0.03 s; a
signal sent to the main thread saw it at 0.00 s. The main thread only wakes when a future
completes, so the delay grows with the longest running gate.

## Goals / Non-Goals

**Goals**

- An interrupt that lands on any thread reaches the caller's cancellation within a short bound.
- The run's existing end state is unchanged: groups cancelled, no passing claim, worker join.

**Non-Goals**

- Changing any gate, declared timeout or proof result.
- Changing how a gate reports its own failure.

## Decisions

- The existing `wait` call gains `timeout=_INTERRUPT_POLL_SECONDS` (0.25 s). The loop already
  tolerates an empty `completed` set, so the change is the constant and the argument; no
  restructuring. Four wake-ups a second cost nothing against a gate run.
- Bound chosen at 0.25 s: it is imperceptible to an operator, and it stays under the one-second
  grace that a cancellation must fit inside.
- Rejected: an unbounded wait plus a handler that wakes the main thread. Python signal handlers
  run on the main thread; nothing can be done from the gate thread that carried the signal.
- Rejected: a declared paradigm parameter. The declared timeouts are whole seconds and name
  operation deadlines, not an internal poll; the process adapter already keeps its own poll
  interval as a module constant.

## Risks / Trade-offs

- A wake-up every 0.25 s while gates run. The pass adds a timeout to a wait that already returns
  whenever a gate completes, so the cost is one futex timeout per interval.
