# Proposal

## Why

R8 of the 0.2.0 gate requires that "the release job runs in a protected environment" (DR-0026),
and the `release-provenance` row that carries it stays unread (DR-0035 "whole, unread"). On
2026-12-14 the owner said 「现在做」 and the forge side was set: the repository now enables immutable
releases, and an environment `release` exists with the owner as required reviewer and a policy that
admits only `main` (GitHub API, read back at 18:44). Neither binds until the publishing job declares
the environment: today `release-publish` runs with `contents: write`, `id-token: write` and
`attestations: write` from any dispatch, protected by nothing but the workflow's own condition.

## What Changes

- The CI model's `release-publish` job declares `environment: "release"`; the provider projection
  writes the key into `.github/workflows/ci.yml`.
- No other job, and no governed repository's pipeline, changes: the release jobs exist only in
  ETHOS's own projection.
- The publication now waits for the owner's approval of a deployment to `release` before it runs.
  Not breaking for adopters, and it changes no verdict for any governed repository.

## Capabilities

### New Capabilities

None. The declaration is the model's own job binding; no requirement text changes, so
`skip_specs: true` applies.

### Modified Capabilities

None.

## Impact

`.config/ci/pipeline.cue` (one field on one job) and its projection `.github/workflows/ci.yml`; a
CHANGELOG `### Changed` line. The `release` environment and immutable releases are forge settings
already applied, recorded in `design.md`, not written by this Change. Failure repair of a publish
run needs a new approval each time, and an immutable release cannot be edited once published; the
design states both.
