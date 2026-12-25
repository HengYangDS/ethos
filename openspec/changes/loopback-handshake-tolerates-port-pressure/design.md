# Design

## Context

Three tests start a real child that connects to a listener the test opened on `localhost`. The
child's `socket.create_connection` fails immediately with `EADDRNOTAVAIL` when the host's
ephemeral ports are all in `TIME_WAIT`; the child exits and the parent blocks in `accept` until
its timeout, so the test fails on a host condition unrelated to what it checks.

## Goals / Non-Goals

**Goals:**

- A transient port exhaustion delays a loopback handshake instead of failing the test.
- No test waits longer than the deadline it already had.

**Non-Goals:**

- No product code change, and no change to what the tests assert.

## Decisions

- **Retry the connect in the child, poll in the parent.** `ready_descendant`'s child retries the
  connect every 0.2 s until the tool deadline; `accept` polls with a 0.5 s socket timeout until
  the same deadline, so a connect that succeeds late is still accepted. The deadline stays
  `seconds("tool")` as before.
- **Same shape in the two standalone loopback cases.** The tier-guard inner case retries for
  30 s; the Git transport child retries until the listener's 10 s wait is over, which is now
  `seconds("tool")` so a late connect is still accepted.

## Risks / Trade-offs

- [A retry loop hides a real refusal] → loopback to a listener the test just opened has no
  other failure mode; the last error is re-raised when the deadline passes, so the test still
  fails with the original error.
