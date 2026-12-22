# Design: A stable release follows the prerelease release path

## Context

See proposal.md, Why. Three places admit a release only as a prerelease today:

- `tools/ci/delivery/release_assets.py` matches the tag with `_PRERELEASE` and converts the
  product version into a PEP 440 prerelease string (`0.2.0b18`). The job runs it with
  `python -B -I` and no project environment, so the module imports only the standard library.
- `.config/ci/pipeline.cue` runs `gh release create ... --prerelease` in the publication job, so
  every GitHub release carries the prerelease mark.
- `tools/ci/delivery/acceptance/acquisition.py` and `journey.py` match a release tag with
  `PRERELEASE`; the rehearsal and the journey refuse a stable tag.

The version form `X.Y.Z` is already accepted by `VERSION`, the release binding and the pin
reader (`src/ethos/repository/release/pin.py`), so only the hosted delivery pipeline narrows it.

## Goals / Non-Goals

**Goals:**

- One release tag form, `vX.Y.Z` or `vX.Y.Z-(alpha|beta|rc).N`, admitted by the assembler, the
  publication step, the journey and a named predecessor.
- A stable release forges its GitHub release without the prerelease mark; a prerelease keeps it.

**Non-Goals:**

- No change to the stage rule, to release admission or to the release binding.
- No change to the GitHub workflow interface (inputs and their names stay as they are).

## Decisions

1. **The tag decides the prerelease mark.** The publication step runs
   `gh release create ... --prerelease=${{ contains(inputs.release_tag, '-') }} ...`. The tag
   already carries the version, so the form has one source and the step reads no file. `gh`
   accepts the explicit boolean (checked against the installed CLI: `--prerelease=false`
   parses). Alternative: a separate step that reads `VERSION` into an output, which adds a step
   and a second read of the same fact.
2. **The assembler admits the same tag form.** `_PRERELEASE` becomes `_RELEASE`,
   `v\d+\.\d+\.\d+(?:-(?:alpha|beta|rc)\.\d+)?`, and `distribution_version` returns a stable
   version unchanged and keeps the PEP 440 mapping for a prerelease. A tag of any other form
   refuses with `release_assets_version_invalid`. The module stays standard-library-only and
   keeps its own pattern: it runs isolated from the project.
3. **The journey and its predecessors admit the same tag form.** `acquisition.PRERELEASE` becomes
   `RELEASE_TAG` with the same optional-suffix pattern; `journey.py` imports it. The revision
   messages say "release version" and "published release tag"; a tag outside the form still
   refuses.
4. **Wording follows behaviour.** Names and docstrings that said "pre-release" for the whole
   path say "release"; the step names stay stable in meaning ("Publish the signed release",
   "Qualify the published release on the adopter journey"). A test reads the step name, so the
   test moves with it.

## Risks / Trade-offs

- [A stable publish changes GitHub's "latest" selection] → it is the intended result for a
  stable release; a prerelease remains excluded as before.
- [Two copies of the release tag pattern] → the assembler cannot import the project under
  `python -B -I`; the copy is one literal and both are covered by unit tests.

## Migration Plan

The change ships inside the `0.2.0` release head; earlier tags are unaffected. No stored state
changes.
