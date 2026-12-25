# Design

## Context

Three tests start a real child that connects to a listener the test opened on `localhost`. The
child's `socket.create_connection` fails immediately with `EADDRNOTAVAIL` when the host's
ephemeral ports are all in `TIME_WAIT`; the child exits and the parent blocks in `accept` until
its timeout, so the test fails on a host condition unrelated to what it checks.

## Goals / Non-Goals

**Goals:**

- A transient port exhaustion delays a loopback handshake instead of failing the test.
- Every wait stays bounded by a declared deadline.

**Non-Goals:**

- No product code change, and no change to what the tests assert.

## Decisions

- **Retry the connect in the child, poll in the parent.** The child retries the connect every
  0.2 s, each attempt bounded by the time left to its deadline, and gives up five seconds
  before the parent's deadline so a connect that succeeds at the end of its window is still
  accepted; `accept` polls with a 0.5 s socket timeout until the parent's deadline. The parent's
  deadline stays `seconds("tool")` (60 s by default) wherever it already was.
- **Same shape in the three standalone loopback cases.** The tier-guard inner case retries for
  30 s inside its 120 s subprocess. The capture and Git transport handshakes had a 10 s wait;
  they now use `seconds("tool")` with the child giving up five seconds earlier. The tests' own
  timeouts (1 s and 0.5 s) still start after the handshake.

## Risks / Trade-offs

- [A retry loop hides a real refusal] → loopback to a listener the test just opened has no
  other failure mode; the last error is re-raised when the deadline passes, so the test still
  fails with the original error.
- [Two tests wait up to 60 s instead of 10 s when the handshake never arrives] → the longer
  wait only applies to a host that is refusing loopback connects; on a healthy host the
  handshake completes in milliseconds.
