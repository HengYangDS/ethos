# Proposal

## Why

GHSA-3qgw-g8j9-rcg4 (CVE-2026-140095), published on 2026-12-01 at 19:08 UTC, reports that
`Version.bump_build()` of the Python package `semver` searches build metadata with a regular
expression that backtracks without bound: a long build identifier without a digit holds the process
for seconds to minutes. ETHOS declares `semver>=3.1.2`, and its lock holds 3.1.2, which the
advisory names. `semver` has releases that fix the advisory, so since its publication the dependency
gate blocks every full proof on `dev`, the release proof of 0.2.0-beta.13 included.

## What Changes

- `pyproject.toml` declares `semver>=3.2.0`, and the Python lock is re-resolved with the locked uv
  under the repository's own release age, so that its one `semver` entry is 3.2.0. No other
  package's entry changes.
- The CI supply image is rebuilt from the moved lock and bound in the CI model.
- `[Unreleased]` gains a Security note.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This changes the locked supply; `skip_specs: true` applies.

## Impact

`pyproject.toml`, `uv.lock` and `CHANGELOG.md` change, and so does the image binding in
`.config/ci/pipeline.cue` with its GitLab projection. The product reads versions with
`semver.Version` in its release acceptance and its changelog reader and calls `bump_build()`
nowhere. 0.2.0-beta.11 and 0.2.0-beta.12 lock `semver` 3.1.2.
