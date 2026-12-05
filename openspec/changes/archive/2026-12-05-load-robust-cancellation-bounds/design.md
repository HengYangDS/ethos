# Design

## Context

`ready_descendant` in `tests/support/subprocesses.py` hands a real child a socket and observes it;
after cancellation the test reads one byte and expects end-of-file, which is how it sees that the
child died. The accepted connection is bounded by `connection.settimeout(2)`. The bound exists so
that a survivor cannot hang the test forever, and two seconds is a guess at how long a killed
child's kernel-side close takes.

Under the proof's own concurrency — twelve pytest workers, coverage, a proof scratch venv — the
guess is wrong on a loaded host: the child dies, but its socket's end-of-file arrives after two
seconds and `recv` raises `TimeoutError` first. Two serial runs of the same tests take about a
second each and always pass, which is why the guess survived until the suite ran under proof load.
Two full proofs at `04c673c8f` (12:11 and 12:28 UTC) failed on exactly these two tests and on
nothing else.

## Goals / Non-Goals

Goals:

- One owner bounds both waits in the helper: the listener already reads `seconds("tool")`, and the
  accepted connection reads the same value.
- A child that genuinely survives still fails the test.

Non-Goals:

- No change to the product's cancellation path; it killed the children in every run read.
- No new retry or polling loop, and no raising a literal to a larger literal.

## Decisions

- **Read the declared tool deadline, not a second literal.** `seconds("tool")` is the paradigm's
  declared tool deadline and already owns the listener's bound; using it for the connection keeps
  one value and removes the hard-coded number the owner forbids.
- **Keep the socket as the evidence.** Waiting on the process object instead would prove that the
  test's handle was reaped, not that the kernel closed the child's file; the socket is the
  stronger observation.
- **Leave the final bound to the test framework.** Every test in the file carries
  `@pytest.mark.timeout(60)`, so even a large declared deadline cannot hang the suite; the
  assertion's own bound only needs to outlast a loaded host's close.

## Risks / Trade-offs

- On a host where the declared tool deadline is long, a truly surviving child now takes longer to
  fail the test; the per-test `pytest.mark.timeout(60)` keeps that bounded, and a survivor still
  fails rather than passes.
- The two places must move together; a future test that copies the helper inherits the fix, and one
  that types its own literal would reintroduce the defect.

## Migration Plan

None: tests only, no data, no product behaviour, no consumer. The Change lands with the batch; the
next full proof's `unit-architecture` gate is its acceptance for the load case.
