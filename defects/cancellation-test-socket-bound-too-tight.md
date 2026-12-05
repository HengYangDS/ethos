+++
title = "The cancellation tests' two-second socket bound fails under a loaded proof host"
state = "open"
since = "v0.2.0-beta.13"
fixed_in = ""
workaround = "Run the two tests outside the proof's concurrency; or land a change that reads the bound from `seconds(\"tool\")`."
+++

Read on 2026-12-05 while proving lane `work/20261204-release-unchanged` at `04c673c8f`.

Two full proofs failed at `unit-architecture` on the same two tests and on nothing else:
`tests/unit/adapters/process/test_capture.py::test_nested_scope_cancels_all_registered_groups_with_
one_budget` and `::test_cancellation_reaches_native_nox_pytest_worker`. Each raised
`TimeoutError: timed out` at `connection.recv(1)` while waiting for a cancelled child's socket to
reach end-of-file. Runs: 12:11 UTC (2 failed of 1157, 156 s) and 12:28 UTC (2 failed of 1155,
163 s), both at `unit-architecture`, with the machine's load around 7-11.

The same two tests pass three of three serial runs on the same tree (about 2.5 s for both), so the
product's cancellation path killed the children; the assertion's bound did not wait long enough.

Cause: `tests/support/subprocesses.py:45` and `tests/unit/adapters/process/test_capture.py:357`
bound the accepted connection with a literal two seconds, while the listener in the same helper
reads the declared tool deadline, `seconds("tool")`. A killed child's socket can close after two
seconds on a loaded host.

The repair is Change `load-robust-cancellation-bounds` on `work/20261204-release-unchanged`: both
connections read `seconds("tool")`, so one owner bounds the handshake and the end-of-file wait, and
a genuinely surviving child still fails the assertion before that deadline and each test's own
`pytest.mark.timeout(60)`.

Scope: every lane whose full proof runs on a loaded host; the gate that blocks is
`unit-architecture`.
