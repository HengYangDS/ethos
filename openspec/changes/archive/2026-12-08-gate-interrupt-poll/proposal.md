## Why

`run_gate_graph` waits on its gate pool with no timeout. A process-directed interrupt that the
kernel hands to a gate thread sets the main thread's pending-signal flag, but the main thread is
blocked in that wait and does not return to Python until a gate completes. Measured on this host
(Python 3.14.10) with four gates of six seconds: the caller saw the `KeyboardInterrupt` after
5.50 s, and the same loop with a bounded wait saw it after 0.03 s. In a real proof the first gate
can run for half an hour, so an operator's `Ctrl-C` may appear to do nothing.

## What Changes

- The gate pool's wait carries a poll bound, so the caller's interrupt reaches
  `command_scope`'s cancellation within that bound instead of when a gate finishes.
- The interruption still ends the run the same way: owned process groups are cancelled before the
  executor joins its workers, and no passing proof claim is produced.
- No gate, timeout or declared parameter changes.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the quality specification already requires an interrupted parallel proof caller to cancel its
groups before the executor joins its workers. This change makes that reachable within a bounded
time; no requirement or scenario changes, so the Change carries no spec delta.

## Impact

`src/ethos/adapters/gates/runner.py` and `tests/unit/gates/test_parallel_proof.py`. Out of scope:
the declared timing parameters, the gate deadlines, and how a gate reports its own failure.
