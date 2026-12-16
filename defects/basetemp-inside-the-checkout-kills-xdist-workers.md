---
title: "A temporary root inside the checkout ends an xdist run as a crashed worker"
state: "open"
since: "v0.2.0-beta.7"
workaround: >-
  Put `--basetemp` outside the checkout, for example under the system temporary directory; the gates
  already do this.
---

A pytest session run with `-n` and a `--basetemp` inside the checkout ends after a few seconds with
`INTERNALERROR`, an `AssertionError: (<nodeid>, <WorkerController …>)` on `assert not crashitem` in
xdist's `worker_workerfinished`, and `no tests ran`; the exit code is 3. The same command with
`--basetemp` under `/tmp` runs the whole suite.

The refusal comes from `tests/conftest.py`: the session-scoped, autouse
`_temporary_root_outside_repositories` asks `work_tree_refusal` about
`tmp_path_factory.get_basetemp()` and, on a refusal, calls `pytest.exit(refusal,
returncode=pytest.ExitCode.USAGE_ERROR)`. Under xdist that fixture runs in every worker, and
`pytest.exit` in a worker ends that worker rather than the session, so the sentence the guard wrote
never reaches the controller's summary and the controller reports the worker crash instead.

Reproduced 2026-12-15 at `fae2eba4a` in the repository's Python 3.14 environment: a run of the whole
suite with `--basetemp=build/…/bt` failed in about 10 s with 12 workers and again with 6, and the
two runs named different crash items, so the item is incidental; changing only `--basetemp` to a
path under `/tmp` let the same command pass 10,743 tests. The gate is not exposed: its pytest
command places `--basetemp` under the attempt's scratch, outside the lane. The hazard belongs to a
person or a session that puts a run's temporary output under `build/`, which the artifact contract
invites for bounded work output.

Found 2026-12-15 with the parallelism experiment (owner item D-157).
