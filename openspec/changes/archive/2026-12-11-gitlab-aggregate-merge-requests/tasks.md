## 1. Extend the aggregate

- [x] 1.1 In `.config/ci/pipeline.cue`, add `|| $CI_PIPELINE_SOURCE == "merge_request_event"` to
      `ethos:hosted-checks`'s rule and give each of its three `needs` entries `artifacts: false`.
      Its completion condition: the CUE compiles and the job shows one rule with two alternatives
      and three mapping entries.
- [x] 1.2 Re-project `.gitlab-ci.yml` through `ethos lane project --apply`. Its completion
      condition: the projected job carries the same rule and three `{job, artifacts}` entries.

## 2. Tests and fast checks

- [x] 2.1 In `tests/architecture/test_gitlab_aggregate.py`, replace the presence check with a walk
      of each needed job's ordered rules for a merge request and a non-main push, assert it resolves
      to run, and assert the aggregate's image and timeout equal the shared ones. Its completion
      condition: the test fails against the pre-change projection and passes after 1.2.
- [x] 2.2 Run `ruff format --check`, `ruff check` (repository policy, `--target-version py312`), the
      architecture tests under `.config/checks/pytest/pytest.toml`, and `ethos lane project
      --check`. Its completion condition: all pass on the head being proposed.

## 3. Close the Change

- [x] 3.1 Correct the archived Change where it stated the merge-gate premise as history rather than
      configuration, as a visible correction rather than a silent rewrite. Its completion condition:
      its proposal and design name the correction and point here.
- [x] 3.2 Archive this Change at the head these checks name. Its completion condition: the archive
      commit exists and this Change is no longer under `openspec/changes/`.

## Workflow follow-up

- Prove the archived head under a host ticket and land it. The full proof runs there and in its own
  slot, not in this Change's tasks.
