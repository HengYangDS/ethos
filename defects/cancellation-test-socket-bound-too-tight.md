+++
title = "The cancellation tests' two-second socket bound fails under a loaded proof host"
state = "closed"
since = "v0.2.0-beta.13"
fixed_in = "v0.2.0-beta.14"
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

Read again on 2026-12-05 23:00–23:5x in the same lane at `2008e73fb`, with both accepted
connections already bounded by `seconds("tool")` (60 on this host). Five files ran together with
`-n 2` at nice 15: `tests/unit/cli/land/test_release.py`,
`tests/unit/release/test_changelog.py`, `tests/unit/repository/test_paradigm_agents_entry.py`,
`tests/unit/kernel/test_result_bound.py` and `tests/unit/adapters/process/test_capture.py`.

- Run 1: 1 failed of 134 at 365 s; the failing call took 61.29 s.
- Run 2 of the same tree: 1 failed of 134 at 389 s.
- Run 3 of the same tree: 134 passed at 367 s.
- Two runs with the child handshake back at its own literal: 134 passed at 343 s and 370 s.

The failing call waits the whole 60 s end-of-file bound, so the two-second literal was not the only
cause: under this suite's load at least one accepted connection had not reached end-of-file after
60 s. The test alone passes in 0.95 s, and its file alone passes 24 of 24 in 7.64 s. Whether the
child survived cancellation or the kernel's close lagged is unproved. The host's load varied widely
across these runs (the same release-test calls took 16 s in one run and 38 s in another), and the
failures fall on the loaded runs without tracking either tree.

This entry stays open: the bound change removes one cause and does not close the case.

Scope: every lane whose full proof runs on a loaded host; the gate that blocks is
`unit-architecture`.

Closed by 0.2.0-beta.14. Read at the release head: the accepted connection and the end-of-file wait read `seconds("tool")` in `tests/support/subprocesses.py` (lines 35, 45 and 73) and `tests/unit/adapters/process/test_capture.py:358`, so one owner bounds the handshake and the wait.
