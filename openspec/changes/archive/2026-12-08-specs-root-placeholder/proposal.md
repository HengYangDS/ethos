# Proposal

## Why

The OpenSpec root audit rejects every member of `openspec/specs/` that is neither a capability
directory, `README.md` nor declared metadata, so an empty `.gitkeep` there is reported as
`openspec_specs_root_entry_unexpected:.gitkeep`. That gap blocks every write admission in the
repository, the commit hook included, and the only repair that the admission recognizes is the
move of a Markdown member to its schema's templates. An empty file is not Markdown and has
nothing to move, so no admitted write can remove it: the repository is deadlocked. The
specification asks for the opposite: `repository-governance`'s scenario `A documentation directory
needs a README` says that an empty directory or `.gitkeep` SHALL be removed.

Reported on 2026-12-05 by the session that governs Symphron, on 0.2.0-beta.13, the only governed
repository holding such a file (added there on 2026-11-19); read again on dev `8e8e7f7e7`
(`repository/openspec/audit.py` `_specs_root_member_gaps`,
`adapters/openspec/lifecycle/root_repair.py` `_relocation_proposal`).

## What Changes

- Write admission recognizes one more exact repair of a rejected specs-root member: the removal of
  one empty regular file there, alone in the patch, under the same conditions as the template move
  (a Work Lane, one complete selected Change, no other governance gap).

Not breaking: the change only stops a refusal; no write that passed before is refused. Under DR-0029
it is a ruled defect fix.

Out of scope: a `lane repair-paradigm` preview that plans edits its apply cannot make because
another owner's gap blocks the admission (recorded as a known-defect candidate of the same class
as a blocked closeout preview).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: ADDED `An empty specs-root placeholder can be removed on its own`.

## Impact

`src/ethos/adapters/openspec/lifecycle/root_repair.py` and its tests; `CHANGELOG.md`. No command,
operation, request field or gap code is added.
