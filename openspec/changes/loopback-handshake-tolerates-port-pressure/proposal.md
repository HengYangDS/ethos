# Proposal

## Why

Proofs 14 to 18 failed in the behavior gate on tests whose child connects back over loopback
(`tests/support/subprocesses.py::ready_descendant`, the tier-guard loopback case and the Git
transport timeout case). On this host the ephemeral port range (49152–65535) is nearly exhausted
for minutes at a time by another local process's rapid loopback connections, so a new connect
fails at once with `EADDRNOTAVAIL`; the child dies before it connects and the parent's `accept`
waits out its whole timeout.

## What Changes

- `tests/support/subprocesses.py`: the `ready_descendant` child retries its loopback connect on
  `OSError` until the tool deadline, and `accept` keeps waiting in short polls until the same
  deadline.
- `tests/architecture/test_tier_guard.py`: the inner loopback case retries the connect for a
  bounded time.
- `tests/unit/adapters/process/test_capture.py` and
  `tests/unit/adapters/test_git_failure_boundaries.py`: the two remaining loopback handshakes
  retry the same way; their wait for the handshake is now the tool deadline instead of 10 s.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no product behaviour changes; the tests still require the real handshake.

## Impact

`tests/support/subprocesses.py`, `tests/architecture/test_tier_guard.py`,
`tests/unit/adapters/process/test_capture.py`, `tests/unit/adapters/test_git_failure_boundaries.py`.
