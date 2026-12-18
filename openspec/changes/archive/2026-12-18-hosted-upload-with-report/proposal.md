# Upload the hosted verification report only when the job wrote one

## Why

The common CI model `.config/ci/verification.cue` gives the GitHub verification job an upload step
with `if: "always()"` and `"if-no-files-found": "error"`. When an earlier step fails or the job is
cancelled, the verification step never wrote its report, yet the upload step still runs and fails
with "no files found", adding a second failure behind the first. A repository that composes the
common model with its own pipeline cannot override a concrete value, so the condition belongs in
the model. The architecture-publisher repository recorded the gap as "Left to ETHOS: the upload
step's condition" in the design of its Change `2026-12-18-harden-the-hosted-ci-workflow`.

## What Changes

- The upload step of the generated GitHub verification job runs only while the job is not
  cancelled and the report file exists:
  `if: "${{ !cancelled() && hashFiles('<report_path>') != '' }}"`, with the declared `report_path`
  interpolated from the model's parameters.
- `"if-no-files-found": "error"` stays: the upload step now runs only when the report is present,
  so a missing file still fails the step.
- A regression in `tests/unit/projection/test_verification_model.py` pins the generated condition,
  the retained `if-no-files-found: error`, the 14-day retention and the report path.
- The GitLab verification jobs, ETHOS's own `.config/ci/pipeline.cue` projections and the report
  format are unchanged.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`quality`: one added requirement, "A hosted verification uploads only a report it wrote"
(`openspec/changes/hosted-upload-with-report/specs/quality/spec.md`).

## Impact

`.config/ci/verification.cue` (the `#Verification` common model, packaged into the ETHOS
distribution), `tests/unit/projection/test_verification_model.py`, and the `quality` capability
delta. Adopters regenerate their hosted workflows from the installed model through `ethos lane
project`; no adopter repository edit is needed. No API, schema or wire change.
