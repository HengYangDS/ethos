# Design

## Context

`LocalGateRunner._run` computed `deadline = monotonic() + gate_timeout(gate)[0]` before
`prepare_command`, which observes the source subjects, reads git state and opens the attempt
directory. `timeout=max(0, deadline - monotonic())` was then handed to `gate_attempt`, and
`Popen.communicate` started its timer with that already-reduced value. When preparation took at
least the gate's timeout, `communicate(timeout=0)` raised `TimeoutExpired` before reading the
pipe, so `result.stderr` was empty while stdout (captured in a file) survived.

## Goals / Non-Goals

**Goals:**

- The declared timeout bounds the command and its provider verification, starting once the
  attempt is prepared.

**Non-Goals:**

- Changing any gate's declared timeout or the `TimeoutExpired` handling.

## Decisions

- **Move the deadline line after preparation.** Preparation is part of setting up the attempt,
  not of the command; it stays bounded by its own git and scratch operations, and the deadline
  then covers the command and its provider verification.

## Risks / Trade-offs

- [A slow preparation now runs outside the declared timeout] → preparation is bounded by its own
  git and scratch operations, and the runner still reports a failure it raises.
