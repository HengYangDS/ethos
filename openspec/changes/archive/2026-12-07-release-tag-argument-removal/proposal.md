# Proposal: release-tag-argument-removal

## Why

0.2.0-beta.14 released through the derived tag: `ethos land --release` read the committed
version, created and pushed the signed tag `v0.2.0-beta.14`, and no hand-supplied value decided
the name. `--tag` survives only as an assertion that must equal what the product already derived,
so the only thing it can do is make the request wrong — and the release build, two documents and
the host release runner still carry it. One release has now run the derived path, so the caller
census D81 deferred is answerable and the option can go.

## What Changes

- **BREAKING** `ethos land --release` no longer accepts `--tag`. The release request carries no
  tag field; the tag is always derived from the committed version.
- The release next action (`release_selection_command`) stops rendering `--tag`, so a reader is
  never handed a form the product refuses.
- The release build's three call sites stop passing it: Nox `build`, Nox `install_smoke` and
  `tools/ci/delivery/release_assets.py`. `build` and `install_smoke` derive the tag from the
  checked-out head's committed version, as `release_assets` already does when the option is
  absent.
- Verification subjects keep their own arguments. `release_journey`'s `--tag`/`--rehearse` and
  `release_binary_scan`'s `--tag` name the artifact under test and create nothing;
  `inputs.scan_tag` and `inputs.journey_tag` still scan and journey an explicitly named tag.
- `docs/guides/release-and-publication.md` and `docs/reference/integration-and-release.md` stop
  offering `--tag`.
- No naming template is built. D81's census found every governed release declaration on `v*`
  (`v` followed by the committed version), so a template has no consumer; its extension point
  stays documented in D81's design.

## Capabilities

### New Capabilities

None. The release tag's behavior already has an owner.

### Modified Capabilities

`repository-governance` — the requirement "Release tags preserve native product version authority"
drops the request-naming clause, and its conflict scenario keeps only an existing tag that names
another object or lacks a trusted signature.

## Impact

- CLI contract `src/ethos/contracts/operations/land.py` (the `tag` field and its release
  selection), `src/ethos/adapters/repo/release.py` (next-action rendering), and the release
  mutation readers that consume `land.tag`.
- CI: `tools/ci/sessions.py` (release build subject parsing and `release_build_tag`),
  `tools/ci/delivery/pipeline.py` (release request validation), `.github/workflows/ci.yml` (the
  `build`, `install_smoke` and `release_assets` call sites).
- Docs: `docs/guides/release-and-publication.md`, `docs/reference/integration-and-release.md`.
- Tests: the land release tests that pass `--tag`, plus a regression that
  `ethos land --release --tag vX` is refused as an unknown option, and the release build
  argument tests.
- One consumer outside the repository: the host release runner types `--tag` in its
  `release-tag.sh`, so it is updated with the same migration; its next preview then carries the
  derived form the product itself renders.
- No tag creation, publication or proof path changes. Tags made before this Change stay valid,
  and a rollback restores the accepted option.
