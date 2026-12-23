# Tasks

## 1. The state of a job that no runner took

- [x] 1.1 Read a cancelled job's annotation and tell an unacquired job, run and peer apart. Done
      when tests of the reader and of the command fail without it, and a cancelled job without the
      annotation still fails its run.
- [x] 1.2 Register `hosted_run_unacquired` with its meaning and repair, and name the state in
      `docs/reference/command-plane.md` and under `[Unreleased]` in `CHANGELOG.md`. Done when the
      refused caller reads the rerun as the next action.

## 2. Review

- [ ] 2.1 One independent review of the whole Change, its findings answered in code or in the
      design.

## Workflow follow-up

- Archive, prove, publish, land and retire with the lane that carries this Change.
