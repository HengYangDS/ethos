# Tasks

## 1. Tolerate a transient loopback connect failure

- [x] 1.1 `ready_descendant` in `tests/support/subprocesses.py` retries the child's connect and
      polls `accept` until `seconds("tool")`.
- [x] 1.2 The tier-guard loopback case and the Git transport timeout child retry their connect
      for a bounded time.
- [x] 1.3 `test_capture.py`, `test_process.py`, `test_hosted_tool_supply.py`,
      `test_git_failure_boundaries.py` and `test_tier_guard.py` pass.

## Workflow follow-up

- Review, archive, prove, publish, land and retire with the lane that carries this Change.
