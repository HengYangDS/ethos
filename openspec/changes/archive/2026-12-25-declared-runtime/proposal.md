# Proposal

## Why

On 2026-12-23 a Codex thread copied a Claude session's holder ref from ETHOS output and used it to
start a lane, commit and prove; ETHOS admitted it on the label alone. Design D6 of
`2026-12-14-lane-write-lease-holder` ends the lineage walk at a runtime without a session marker,
which is right, but it dropped the runtime that the walk had already observed, so nothing could
tell a Codex process from the Claude session its label named. The owner decided on 2026-12-24
09:30:50 that ETHOS refuses a label that names another runtime and that Codex uses its own
identity (owner record D-239).

## What Changes

- The agent runtimes ETHOS observes are declared in one table: the accounting name the process
  table reports, and the variable that runtime sets for its own session (none when it declares
  none). Adding a runtime is one row; no rule names a runtime.
- The observed identity keeps the name of the nearest agent runtime, whether or not that runtime
  declares a session marker.
- A holder ref or actor that names any runtime other than the one observed is refused with
  `lease_holder_ref_names_another_runtime:<ref>`, at lane start and at every lane write. There is
  no exemption for a runtime outside the table or for a test label: a ref names a runtime in one
  fixed position of its shape, and an observed caller acts only under refs of its own runtime. The
  step names the runtime the caller runs under, and for a derived caller its own ref.
- A caller with no agent runtime above it, a detached proof or landing, is decided as before.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: a declared or derived caller acts only under a ref that names the
  runtime observed in its lineage.

## Impact

`src/ethos/adapters/holder_identity.py`, `src/ethos/contracts/coordination.py`,
`src/ethos/contracts/codes/gaps.toml`, their tests and test fixtures, the `repository-governance`
delta and `CHANGELOG.md`. No gap or verdict changes for a caller whose label names its own runtime
or for a caller with no runtime above it. A Codex session writes under an
`agent:codex:session:<id>` ref of its own.
