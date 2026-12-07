# Design: release-tag-argument-removal

## Context

See [proposal.md](proposal.md) — Why. The facts this design rests on, read at `d379cb3d8`:

- The request field is `LandRequest.tag` in `src/ethos/contracts/operations/land.py`, selected
  only by `_RELEASE`; the next action is rendered by `release_selection_command`
  (`src/ethos/adapters/repo/release.py:56`), whose callers are the pre-push admission hook
  (`src/ethos/adapters/admission/git_admission.py:435`) and the release selection
  (`src/ethos/adapters/mutation/accepted/_selection.py:57`).
- Hosted release bytes are admitted by the signed tag: `_release_source_identity`
  (`tools/ci/delivery/pipeline.py`) requires the tag when one is given, and otherwise requires a
  repository proof that a hosted runner does not hold.
- The release publication and journey jobs check out `refs/tags/<release_tag>`
  (`.github/workflows/ci.yml`), so on that checkout the head's committed version equals the tag's
  version.
- `tools/ci/delivery/release_assets.py` already falls back to `v` + the version file when `--tag`
  is absent.

## Goals / Non-Goals

Goals:

- One source for the release tag name: the committed version, read by the product.
- No offered form that can only fail the request.
- Hosted builds keep admitting bytes by the signed tag, derived instead of passed.

Non-Goals:

- Tag creation, signing, publication, proof and the existing-tag conflict checks do not change.
- No naming template. D81's census found every governed release declaration on `v*`; the
  extension point stays documented in D81's design.
- Verification subjects keep naming their subject: `release_journey`'s `--tag`/`--rehearse`,
  `release_binary_scan`'s `--tag`, and the workflow's `scan_tag` / `journey_tag` inputs create
  nothing and are not part of this removal.

## Decisions

**D1. Remove the request field, not only its rendering.** `LandRequest.tag` goes, `_RELEASE` loses
`tag`, `release_selection_command` loses its parameter, and both callers stop passing it. A
request that types `--tag` is refused by the command surface as an unknown parameter before any
effect — the spec's new scenario. Alternative: a deprecated no-op option; rejected because it
keeps a hand-supplied value whose only effect would be silence, and the census shows no caller
needs a transition period.

**D2. Derive the tag inside the build sessions from the head's committed version.** `build` and
`install_smoke` (`tools/ci/sessions.py`) stop reading `--tag`; for a release request (not a
rehearsal) they derive `v` + the head's committed version, and pass that name to
`pipeline.build` only when this checkout's `refs/tags/<name>` is an annotated tag peeling to the
head. A hosted runner checks out the signed tag and keeps the signed-tag admission, unchanged. A
local build that has not tagged the head yet keeps the repository-proof path it always used;
passing the derived name unconditionally would make that local build demand a signed ref it does
not hold. Alternative: read the name from the checked-out tag ref; rejected because it fails
where a local build holds the tag object but not the ref, and the version already owns the name.

**D3. Delete the session-level tag reader with its last consumer.** `release_build_tag` and the
`--tag` entry in `_release_arguments` (`tools/ci/delivery/pipeline.py`) exist only to carry the
session argument; both go. `pipeline.build` keeps its `release_tag` keyword: the session now
passes a derived value, and the signed-tag admission path is untouched.

**D4. Change only the call site in `release_assets.py`.** Its derivation from the version file
already exists; the workflow stops passing the option there.

**D5. Documents state the derived form only.** `docs/guides/release-and-publication.md` and
`docs/reference/integration-and-release.md`.

**D6. A stored request is not replayed under the new parser.** A release request stored before
the upgrade names the option and would be refused after it. No release is in flight at landing
time (0.2.0-beta.14 released on 2026-12-07); a repeat is re-derived and reports `unchanged`,
because the version tag already exists at the head.

## Risks / Trade-offs

- [A script still types the option] → the request is refused before any effect with a usage
  error, and the next action no longer offers the form, so the documented command is the working
  one. Declared **BREAKING** in the proposal.
- [The session derives a tag the runner cannot verify] → derivation reads the checked-out head's
  committed version, and the same signed-tag check still runs; a mismatch fails exactly where a
  wrongly passed option failed.
- [The host release runner types the option] → its `release-tag.sh` is updated in the same
  migration batch, and its next preview uses the product's rendered form.
- [An adopter's workflow passes the option to a Nox session] → the session now refuses an unknown
  argument instead of accepting it; the upgrade note names it, and no governed release flow does
  so today.

## Migration Plan

- Lands on `candidate/dev`; reaches users in the release after `0.2.0-beta.14`.
- Before landing, confirm no release request is in flight.
- Rollback reverts the Change: the option returns, and tags created meanwhile stay valid because
  nothing about tag creation or admission changes.

## Open Questions

None.
