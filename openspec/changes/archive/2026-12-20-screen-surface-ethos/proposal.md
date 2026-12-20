# Proposal

## Why

The reader Change `screen-surface` declares the `Screen Surface` standard, the `[screen] modules`
profile section and the two reporting obligations `screen-output` and `structured-logging`; it
names ETHOS's own declaration and compact-JSON repair as this follow-up so that the writer follows
the reader. The installed hook runtime validates `.ethos/profile.toml` with the accepted dev
profile model, which refused `[screen]` until that Change's model is the accepted runtime.

Measured on the archived head `10b752edb` with the profile read as empty, the paradigm report
names 29 gaps over 25 files: 17 `screen-output` and 12 `structured-logging`, four files in both.
Writing to standard error from event modules and to standard output from the CLI modules is the
intended shape; the gaps come from the absent declaration and from compact JSON printed to
standard output.

## What Changes

- `.ethos/profile.toml` declares `[screen] modules` as the exact 25 tracked files the scan names.
- Five `tools/ci` prints in three files (`dependency_audit.py`, `mcp.py`, `ci_projection.py`) and
  seven Node `JSON.stringify` stdout sites in six gate helpers print their JSON document with a
  two-space indent (`indent=2`, or `null, 2` for `JSON.stringify`); their callers already parse the
  JSON.
  The `JSON.stringify` fed to the digest in `configuration.mjs` is not a standard-output write
  and stays as it is.
- `CHANGELOG.md` records both under `Unreleased`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The paradigm requirements are unchanged; this Change declares ETHOS's own surface and
repairs its compact JSON.

## Impact

- `.ethos/profile.toml`: the `[screen]` section.
- `tools/ci/dependency_audit.py`, `tools/ci/delivery/acceptance/mcp.py` and
  `tools/ci/ci_projection.py`: the indented prints.
- `src/ethos/adapters/gates/javascript/analysis.mjs`, `javascript/selection.mjs`,
  `prettier-ignored.mjs`, `provenance/archive.mjs`, `src/ethos/adapters/openspec/configuration.mjs`
  and `relocation.mjs`: the indented `JSON.stringify` output.
- `CHANGELOG.md`: one `Unreleased` entry.
- Out of scope: arming either obligation, any visual redesign, and every other governed
  repository; each repairs in its own Change.
