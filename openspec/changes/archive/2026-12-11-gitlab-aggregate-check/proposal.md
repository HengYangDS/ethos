## Why

GitLab's merge gate reads the source branch's pipeline, and nothing asserts that the jobs the spec
requires on that pipeline were created. An edit to the rule lists can drop `ethos:host-conformance`
or `ethos:npm` from every `dev` push — the pipeline stays green, and the merge gate passes on a set
that is missing a job. GitHub closes this with `hosted checks`, which asserts each per-push job's
expected result; GitLab has no equivalent.

## What Changes

- Add one job, `ethos:hosted-checks`, to the CI source `.config/ci/pipeline.cue`, whence
  `.gitlab-ci.yml` is projected.
- It runs on a push to a branch other than `main` — the `dev` and `proposal/*` pushes GitLab
  creates a pipeline for — and `needs` `ethos:commit-policy`, `ethos:host-conformance` and
  `ethos:npm` with non-optional `needs`. A needed job absent from the pipeline makes pipeline
  creation fail, so presence is the assertion and no script reads another job's result.
  Correction (2026-12-11, review finding 1): merge-request pipelines are enabled by the
  configuration too, and this Change did not cover them; `gitlab-aggregate-merge-requests` does.
- Its script only echoes the three job names and exits zero; the job carries no gate and produces no
  artifact.
- No change to the five existing GitLab jobs, to their rules, or to any Forge setting.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The spec requirement this implements already exists: `quality` — "Each Forge verifies a
published commit once" says a `dev` or proposal push on GitLab runs commit policy, host conformance
and the npm package tests. This change adds the assertion that they ran.

## Impact

- `.config/ci/pipeline.cue` and its projection `.gitlab-ci.yml`.
- The projection check and the tests that read the projected pipeline.
- No runtime code, no Forge setting, no proof gate.
- Cost: one job per non-main push, on the shared CI image, a few seconds.
