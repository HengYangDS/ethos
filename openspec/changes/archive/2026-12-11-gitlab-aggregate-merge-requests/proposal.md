## Why

`gitlab-aggregate-check` added an aggregate job that asserts the job set of a branch push. GitLab
also creates merge-request pipelines — the workflow's first rule and `ethos:commit-policy`'s two
merge-request rules enable them — and when one exists it becomes the merge request's head pipeline,
which is what the merge check reads. That pipeline would carry no aggregate, so an MR-only rule
exclusion would be invisible at exactly the gate the aggregate was built for. The review of
`gitlab-aggregate-check` found this.

## What Changes

- The aggregate's rule gains `$CI_PIPELINE_SOURCE == "merge_request_event"`. The three jobs it needs
  all exist in a merge-request pipeline: commit policy by its merge-request rules (the diff base is
  always set there), host conformance and npm by `commitScopedRules`' final `on_success`.
- Its `needs` entries declare `artifacts: false`: the job reads no artifact of the three, so it
  downloads none. The design of the previous Change already claimed this; now the projection says it.
- The test asserts each needed job's rule list resolves to running for a merge request, not merely
  that a matching clause exists somewhere.
- The archived Change's proposal and design are corrected where they stated the merge-gate premise
  as a property of the pipeline history rather than of the configuration.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality`: the requirement "A branch-push pipeline holds the three jobs GitLab owes it" extends to
  merge-request pipelines in its text and its scenarios; its title stays as its identity, so it
  still names branch pushes while the requirement now covers both events. Correction (2026-12-11,
  review finding 3): this bullet first said the name changes with the text; it does not.

## Impact

- `.config/ci/pipeline.cue`, its projection `.gitlab-ci.yml`, `tests/architecture/test_gitlab_aggregate.py`.
- Corrected text in `openspec/changes/archive/2026-12-11-gitlab-aggregate-check/`.
- No runtime code, no Forge setting, no proof gate.
