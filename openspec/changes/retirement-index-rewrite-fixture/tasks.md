# Tasks

## 1. The fixture

- [ ] 1.1 Reproduce the failure: with the index file's modification time set later than every
      entry before `git status`, both tests fail as in the proof. Done when both fail with the
      proof's assertion and `DID NOT RAISE` respectively.
- [ ] 1.2 Add the helper that sets the index file's modification time to a tracked file's, runs
      `git status --porcelain` and asserts a new inode, and call it from both tests. Done when
      `ruff check` and `ruff format --check` pass on the file and both tests pass.
- [ ] 1.3 Run the whole file serially and under `-n 2`, each three times. Done when every run
      passes.

## 2. The record

- [ ] 2.1 After the lane is refreshed onto a candidate that holds
      `defects/retirement-index-rewrite-test-timing.md`, close the entry with this Change as its
      repair. Done when the entry reads `state: "closed"` and Prettier accepts it.

## Workflow follow-up

- The next full proof's `unit-architecture` gate is the acceptance on a loaded host.
