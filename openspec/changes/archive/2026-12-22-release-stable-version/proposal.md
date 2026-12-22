# Proposal: A stable release follows the prerelease release path

## Why

The release pipeline admits only a prerelease product version, so the formal `v0.2.0` release
cannot be assembled, published or qualified by it: the assembler refuses a tag without a
prerelease suffix, the publication step marks every GitHub release a prerelease, and the adopter
journey refuses a stable tag. The owner asked to push the formal 0.2.0 release forward on
2026-12-22 23:38 (「推进正式发版，你自行做最佳决策，要求全面干净彻底，追求理想终态，上位本质思考」).
A stable release needs the same assembly, attestation, publication and hosted journey that a
prerelease already receives.

## What Changes

- The release assembler admits a stable `vX.Y.Z` tag as well as a prerelease
  `vX.Y.Z-(alpha|beta|rc).N` tag. The distribution version of a stable release is its own
  version; a prerelease keeps its PEP 440 form.
- The CI publication marks the forge release as a prerelease only when the tag carries a
  prerelease suffix. The native owner is `.config/ci/pipeline.cue`; its projections are
  regenerated.
- The hosted adopter journey accepts a stable release tag for a rehearsal and for a published
  release, and an earlier published stable release as a named predecessor.
- The release guide no longer calls the published artifact a prerelease where it holds for every
  release.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `distribution`: a stable release follows the prerelease release path (assembly, publication
  and hosted journey).

## Impact

`.config/ci/pipeline.cue`, its generated projections (`.github/workflows/ci.yml` and the GitLab
CI surface), `tools/ci/delivery/release_assets.py`,
`tools/ci/delivery/acceptance/acquisition.py`, `tools/ci/delivery/acceptance/journey.py`, their
unit tests, `docs/guides/release-and-publication.md` and the `[Unreleased]` notes in
`CHANGELOG.md`. No gate row and no existing requirement changes.
