# Proposal

## Why

The `module-layout` gate refuses two imports in the accepted-ref restore code, and the
`unit-architecture` decision-density check finds `applied_restore` and `accepted_provenance_heads`
above the complexity threshold (16 > 15). The archived Changes `restore-accepted-to-attested-head`
and `restore-accepted-changelog-entry` admit no material edit outside their archive commits, so
the corrections land under a Change of their own.

## What Changes

- Import `RESTORE` in `src/ethos/adapters/admission/ref_move_policy.py` without an alias and
  compare the attested predicate against `RESTORE`.
- Rename the restore attestation builder `_record` to `restore_record` in
  `src/ethos/adapters/mutation/accepted/restore.py`, and update its call site and unit test.
- Extract `_plan_effects` and `_worktrees_pending` from `applied_restore` in
  `src/ethos/adapters/repo/commit/accepted_restore.py`, and `_candidate_accepted_heads` from
  `accepted_provenance_heads` in `src/ethos/adapters/repo/commit/provenance.py`, so both
  functions score at or below the threshold.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The change renames imports and moves helpers only; no behavior or requirement changes.

## Impact

- `src/ethos/adapters/admission/ref_move_policy.py`,
  `src/ethos/adapters/mutation/accepted/restore.py`,
  `src/ethos/adapters/repo/commit/accepted_restore.py`,
  `src/ethos/adapters/repo/commit/provenance.py`, and
  `tests/unit/mutation/test_accepted_restore.py`. No contract, specification or behavior changes.
