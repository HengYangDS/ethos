# Tasks

## 1. Request surface

- [x] 1.1 Remove `tag` from `LandRequest` and from `_RELEASE` in
      `src/ethos/contracts/operations/land.py`. Done when `ethos land --release --tag vX` is refused
      before any effect and `ethos land --help` lists no `--tag`.
- [x] 1.2 Remove the `tag` parameter from `release_selection_command`
      (`src/ethos/adapters/repo/release.py`) and from its two callers
      (`src/ethos/adapters/admission/git_admission.py`,
      `src/ethos/adapters/mutation/accepted/_selection.py`). Done when a rendered release next
      action contains no `--tag`.

## 2. Release build

- [x] 2.1 Derive the release tag in `build` and `install_smoke` (`tools/ci/sessions.py`) as `v`
      followed by the head's committed version, passed only when this checkout's annotated tag
      peels to the head; delete `release_build_tag` and the `--tag` entry in `_release_arguments`
      (`tools/ci/delivery/pipeline.py`), keeping `pipeline.build`'s `release_tag` keyword and its
      signed-tag admission. Done when a untagged local release build keeps the proof path, a
      checkout holding the tag derives the name, and a passed `--tag` is refused as an unknown
      argument.
- [x] 2.2 Stop passing `--tag` at the `build`, `install_smoke` and `release_assets` call sites in
      `.github/workflows/ci.yml`, leaving the scan and journey subject tags. Done when those three
      lines carry no `--tag` and the workflow parses.

## 3. Documentation

- [x] 3.1 In `docs/guides/release-and-publication.md` and
      `docs/reference/integration-and-release.md`, state that the tag is derived and that the
      request does not name it. Done when both read that way and the repository's formatter
      accepts them.

## 4. Tests and validation

- [x] 4.1 Update the land release tests that pass `--tag` and add the refusal regression. Done when
      the CLI land release tests pass whole in the lane.
- [x] 4.2 Update the build, `install_smoke` and pipeline argument tests and add the derivation
      case. Done when those test files pass whole in the lane.
- [x] 4.3 `openspec validate release-tag-argument-removal --strict` passes for this Change.

## Workflow follow-up

- The lane's full proof runs on the archived head, alone in its host ticket, and the landing
  admits it; it is no task box.
- The host release runner's `release-tag.sh` is updated to the rendered form once the product
  carries the Change; its next preview then shows no `--tag`.
- An adopter whose own workflow still passes the option learns it from the upgrade note; no
  governed release flow passes it today, and none is a task here.
