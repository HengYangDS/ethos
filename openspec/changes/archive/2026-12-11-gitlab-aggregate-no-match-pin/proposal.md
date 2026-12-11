## Why

`gitlab-aggregate-review-fixes` taught the rule walk that a list matching nothing keeps the job out,
and its tasks say a case pins that rule. The case was never committed: the file holds two tests, and
neither of them fails if the walk goes back to answering "runs" when no clause matches. GitLab adds a
job only when one of its rules matches, so that regression would report a job as present in a
pipeline that excludes it, and the suite would stay green.

## What Changes

- Add one test to `tests/architecture/test_gitlab_aggregate.py`: a rule list holding only the
  `schedule` clause resolves to running for the schedule event and to not running for a merge
  request and for a push to a branch other than `main`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes; the test pins the helper the accepted `quality` requirement's
scenarios rely on.

## Impact

- `tests/architecture/test_gitlab_aggregate.py`.
- No runtime code, no CUE source, no projection, no Forge setting, no proof gate.
- Out of scope: extending the walk to further GitLab clauses beyond the set it already resolves.
