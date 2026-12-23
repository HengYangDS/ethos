# Proposal

## Why

ETHOS still carries four migrations of local state that ran once. Each turns a shape that an early
release wrote into today's. Read on 2026-12-23, none of the 20 governed repositories and nothing in
this host's store holds one of those shapes any more. The code and its tests take room that the
second landing of the history rebuild needs, under a test ceiling with 1,705 lines left.

## What Changes

- **BREAKING**: `ethos hook install` no longer removes `ethos-runtime-python` from the Git common
  directory, and its result no longer carries `legacy_runtime_locator`.
- **BREAKING**: a Lease table of the first shape is no longer migrated. It is an incompatible state,
  whose one recovery is the authorized reset that exists today.
- **BREAKING**: a runtime manifest of schema version 2 no longer names its source. It stays an
  invalid manifest, which an install replaces.
- **BREAKING**: `ethos hook retire-supply` plans only the consumer records whose repository is gone.
  Its mode for installations pinned before consumers were recorded leaves, with `--release-absent`
  and `--grace-days`, since the one mode left needs neither.

A repository that still holds one of these shapes installs 0.2.0 first, which migrates it.

Out of scope, because something still reads them: the `http:ethos` pin form, branch role renames,
version 1 release records, legacy gate provider names and the departing page states.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `distribution`: the requirement on the old runtime locator leaves.
- `runtime-activation`: activation and recovery name no migration of an earlier Lease table.

## Impact

- `src/ethos/adapters/store/state/schema.py`, `src/ethos/adapters/repo/hook/activation.py`,
  `src/ethos/adapters/repo/hook/observation.py`, `src/ethos/adapters/repo/runtime/selection.py`,
  `src/ethos/adapters/repo/runtime/materialization/host_retention.py`,
  `src/ethos/application/hook/installation.py`, `src/ethos/application/console.py`,
  `src/ethos/contracts/operations/hook.py` and the gap codes.
- Their tests, the command reference, `docs/reference/command-plane.md`,
  `docs/architecture/local-state.md` and `CHANGELOG.md`.
