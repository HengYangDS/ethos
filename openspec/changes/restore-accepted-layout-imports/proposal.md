# Proposal

## Why

The `module-layout` gate refuses two imports in the accepted-ref restore code. The archived Changes
`restore-accepted-to-attested-head` and `restore-accepted-changelog-entry` admit no material edit
outside their archive commits, so the correction lands under a Change of its own.

## What Changes

- Import `RESTORE` in `src/ethos/adapters/admission/ref_move_policy.py` without an alias and
  compare the attested predicate against `RESTORE`.
- Rename the restore attestation builder `_record` to `restore_record` in
  `src/ethos/adapters/mutation/accepted/restore.py`, and update its call site and unit test.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The change renames imports only; no behavior or requirement changes.

## Impact

- `src/ethos/adapters/admission/ref_move_policy.py`,
  `src/ethos/adapters/mutation/accepted/restore.py`, and
  `tests/unit/mutation/test_accepted_restore.py`. No contract, specification or behavior changes.
