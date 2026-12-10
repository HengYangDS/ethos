# Proposal

## Why

When the prepared Node package supply does not match the repository's `package-lock.json`, the
OpenSpec adapter reports `openspec_official_cli_missing`, and every OpenSpec gate then reads as
though the official CLI were absent. On 2026-12-10 a lane that carried the main checkout's stale
`ETHOS_NODE_PACKAGE_SUPPLY` saw fourteen gates blocked this way, and the real cause —
`node_package_supply_lock_mismatch` — appeared nowhere in the result, so the diagnosis cost a
session its first hour. No entry under `defects/` records it.

## What Changes

- One entry is added under `defects/` in the YAML front matter form:
  `openspec-missing-names-a-supply-lock-mismatch`. It states the cause, the mechanism by which the
  cause is lost, the workaround, and that a repair belongs to the supply resolution.
- The entry's `since` is `v0.2.0-beta.1`: `_source_runtime` has caught and dropped the resolver's
  refusal since `515d62905`, which every `v0.2.0-beta.*` tag contains.

Not breaking: no command, gate, test or shipped file reads `defects/`.

Out of scope: repairing the defect, which belongs to `node_package_supply` and the OpenSpec
adapter's resolution rather than to a defect entry; changing the form of an entry.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, so the Change sets `skip_specs`.

## Impact

- `defects/`: one entry added, 100 in all.
- `CHANGELOG.md`: one line under Unreleased → Changed.
