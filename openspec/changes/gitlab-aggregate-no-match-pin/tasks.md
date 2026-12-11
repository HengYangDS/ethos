## 1. Pin the no-match case

- [x] 1.1 Add `test_a_rule_list_that_matches_nothing_keeps_the_job_out` to
      `tests/architecture/test_gitlab_aggregate.py`. Its completion condition: a list holding only
      the `schedule` clause runs for the schedule event and does not run for a merge request or a
      push to a branch other than `main`, and the file's tests pass.

## 2. Fast checks

- [x] 2.1 Run `mise run check` and the test file under `.config/checks/pytest/pytest.toml`. Its
      completion condition: both pass and the working tree holds no other change.

## Workflow follow-up

- Prove this head under a host ticket and land it with the lane.
