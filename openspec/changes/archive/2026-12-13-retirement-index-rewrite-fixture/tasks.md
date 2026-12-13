# Tasks

## 1. The fixture

- [x] 1.1 Reproduce the failure: with the index file's modification time set later than every
      entry before `git status`, both tests fail as in the proof. Done when both fail with the
      proof's assertion and `DID NOT RAISE` respectively. Read 2026-12-12 23:41Z: 2 failed, one
      with "the fixture did not rewrite the index", one with `DID NOT RAISE OutcomeError`.
- [x] 1.2 Add the helper that sets the index file's modification time to a tracked file's, runs
      `git status --porcelain` and asserts a new inode, and call it from both tests. Done when
      `ruff check` and `ruff format --check` pass on the file and both tests pass. Both ruff
      checks pass; both tests pass, also with the index first set ten seconds later than the
      tracked file (5 passed).
- [x] 1.3 Run the whole file serially and under `-n 2`, each three times. Done when every run
      passes. Six runs, 5 passed each, 10 to 13 s.
- [x] 1.4 Answer the independent review in code and design: the optional lock, the docstrings'
      premise, the proposal's timing account, the helper's name and file, and these tasks' evidence.
      Done when the file passes with and without an ambient `GIT_OPTIONAL_LOCKS=0`, ruff passes
      and `openspec validate --strict` accepts the Change.

## 2. The record

- [x] 2.1 After the lane is refreshed onto a candidate that holds
      `defects/retirement-index-rewrite-test-timing.md`, close the entry with this Change as its
      repair. Done when the entry reads `state: "closed"` and Prettier accepts it. Closed on the
      refreshed base 9eab17bf2; Prettier accepts both files.

## Workflow follow-up

- The next full proof's `unit-architecture` gate is the acceptance on a loaded host.
