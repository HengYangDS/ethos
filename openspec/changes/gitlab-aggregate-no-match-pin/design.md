## Context

`tests/architecture/test_gitlab_aggregate.py` resolves each job's GitLab rules with `_runs`. The
review of `gitlab-aggregate-check` found that the walk read "no clause matched" as "the job runs";
`gitlab-aggregate-review-fixes` fixed it with `return False` after the loop and states in its tasks
that a case pins the rule. The committed file has two tests, and both pass under either fallthrough:
the first pins the aggregate's own rule, the second walks the three needed jobs over three events
and asserts they run, which a "runs on no match" fallthrough also satisfies.

## Goals / Non-Goals

- Goal: one test fails if the walk answers "runs" when no rule matches.
- Non-goal: widening the walk's known clause set, or pinning GitLab's other rule attributes.

## Decisions

- Pin the case directly on `_runs` rather than through the projected jobs: the defect is in the
  resolver, so the test names the resolver and needs no fixture. A list holding only the `schedule`
  clause is the smallest input that matches nothing for the two merge-gated events.
- Keep the test in the existing file: it exercises the same helper the file's other tests use, and
  the repository limits one test file to 500 lines, which this stays far below.

## Risks / Trade-offs

- The event names are the walk's own vocabulary, not GitLab's environment. A reviewer can check
  them against the clauses already in the file; the alternative is a fixture that couples the test
  to the projection for no gain.

## Migration Plan

None.

## Open Questions

None.
