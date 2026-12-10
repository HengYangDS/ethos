## Why

Before an adoption exit or a runtime generation is reclaimed, ETHOS resolves each absolute
path that the host's process listing names, so that a generation still in use is kept. When a
listed command names another process's descriptor, such as `/dev/fd/42` in a shell's process
substitution, macOS answers that the descriptor is bad, because the name is resolved against
the observer's own descriptor table. ETHOS reads that answer as a host failure, so a single
such process anywhere on the host defers every reclamation and blocks every exit with
`adoption_exit_runtime_use_unknown`. On 2026-12-10 one such process made two full proofs of an
unrelated documentation lane fail in the hook exit and activation tests.

## What Changes

- Read a listed name whose resolution reports a bad descriptor as absent, as a name that does
  not exist or that the observer may not look at is read today. Other host failures keep
  deferring.
- Add a `repository-governance` requirement that states this, with its own scenario; the
  reclamation requirement it extends stays as it is, because a second active Change already
  modifies it.
- Add a regression that lists a foreign descriptor and expects the reclamation to complete.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: generation reclamation reads a listed foreign descriptor as absent.

## Impact

`src/ethos/adapters/repo/runtime/retirement.py`, its listing regressions, and the
`repository-governance` specification. Adoption exit and runtime cleanup stop deferring on
hosts where a process names a descriptor path; no other observation changes.
