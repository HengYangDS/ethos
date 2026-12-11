---
title: "The cancellation tests' two-second socket bound fails under a loaded proof host"
state: "open"
since: "v0.2.0-beta.13"
workaround: >-
  Land the repair in lane `work/20261211-actionable-refusals`; until it lands, run the test outside
  the proof's concurrency.
---

Read on 2026-12-05 while proving lane `work/20261204-release-unchanged` at `04c673c8f`.

Two full proofs failed at `unit-architecture` on the same two tests and on nothing else:
`tests/unit/adapters/process/test_capture.py::test_nested_scope_cancels_all_registered_groups_with_one_budget`
and `::test_cancellation_reaches_native_nox_pytest_worker`. Each raised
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

Read again on 2026-12-07 at the 0.2.0-beta.14 release head: the bound change is the last commit that touches either file, the entry above already records that two of three suite runs still failed under load after it, and the cause remains unproved, so this entry stays open across 0.2.0-beta.14.

Read again on 2026-12-12 during the full proof of head `473a00edb`: two proofs in a row (tickets
`35771` and `6502`) failed on this one test with `TimeoutError` after the whole 60 s bound (the
call took 61.74 s), while the gate's other tests in the same run took 20-24 s against about 1 s.

Cause, read from `src/ethos/adapters/process.py` at `473a00edb`: the test drove cancellation
through `run_command(..., timeout=0.1)`. Its timeout cleanup sends SIGINT to the launch's process
group, waits one second, then SIGKILLs that group. The three groups the launch owns sit in their
own process groups (`process_group=0`), so only the launch process can end them; when it does not
reach its own cancellation inside that second, the outer SIGKILL orphans them and their sockets
never close. The proof's gate graph had `local-install-smoke` running beside this gate. So the test
required a scheduling guarantee across a signal boundary that the product does not make.

Repair, in lane `work/20261211-actionable-refusals`: the test lets the three children handshake,
then interrupts the launch itself, and reads the duration the launch records around
`command_scope`'s own cancellation. All three sockets must reach end-of-file, and that duration
must stay under one second, so one shared grace (0.5 s) is still told apart from one grace per
group. Red check on the same tree with a per-group grace in `cancel()`: the recorded duration was
1.51 s and the test failed.

Unchanged limit: a caller that starves a child for longer than that child's own grace can still
orphan the child's children. This test no longer depends on that crossing, and no product change is
made here.
