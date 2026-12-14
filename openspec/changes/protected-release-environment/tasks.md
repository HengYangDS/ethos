# Tasks

## 1. The declaration and its projection

- [x] 1.1 Declare `environment: "release"` on the model's `release-publish` job in
  `.config/ci/pipeline.cue`, next to its `permissions`; verify by reading the job back and by
  `cue` compiling the model through the product's own projection.
- [x] 1.2 Project both workflows with the product's own command and confirm the generated
  `.github/workflows/ci.yml` differs only by the `environment: release` key on `release-publish`,
  while `.gitlab-ci.yml` is unchanged; verify with the projection and `git diff`.
- [x] 1.3 Add one `### Changed` line to `CHANGELOG.md`'s `[Unreleased]` section naming the protected
  release environment, immutable releases and what 0.2.0's publication now waits for.

## 2. Verification

- [ ] 2.1 The lane's format checks pass on the committed head (`lane format --check` twice).
- [ ] 2.2 The static checks, architecture tests and readiness tier pass on the committed head; the
  pre-check passes under its host ticket on the archived tree.
- [ ] 2.3 The full proof passes under its host ticket, the Change is archived, and the archived
  head is what lands.

## Workflow follow-up

- Publish dev and main to both peers; retire the lane.
- The row `release-provenance` stays open for its other parts (install-time signer verification),
  recorded at the 12-17 cut.
