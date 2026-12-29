# Proposal

## Why

During the 2026-12-28/29 signature repair of the governed repositories, `ethos lane
repair-signature --apply` on di-effect wrote its RESULT attestation and was refused with
`attestation_member_too_large:<id>` (the attestation set's 1 MiB member bound), leaving
`partial_transition` with the refs unmoved. The RESULT record stores the whole plan
(`plan.model_dump`) in `payload.body.plan`; the plan's facts carry `signature_repair` =
the coordinates, which already hold the full corrections history (di-effect: 2,235
corrections, ATTEMPT 784,992 bytes). The RESULT therefore repeats the coordinates and is
about twice the ATTEMPT, past 1 MiB. A retry rebuilds the same RESULT and is refused
again. dmgr (262 corrections) passed at 355 KB; ETHOS (905 corrections) is near the bound.

## What Changes

- `repair_record(RESULT, ...)` in `src/ethos/adapters/mutation/accepted/signature.py`
  stores `replacement` and `plan_digest` only, not the plan copy.
- `validate_signature_result` (`src/ethos/adapters/repo/commit/signature.py`) recompiles
  the expected plan from the coordinates and the replacement (as it already did) and
  accepts a record with or without the stored plan: a record with a stored plan must
  still equal the recompiled plan; a record without one must carry the plan digest on
  the envelope and in the body equal to the recompiled plan's digest.
- `completed_signature_repair` (`src/ethos/adapters/repo/commit/repaired.py`) recompiles
  the plan the same way instead of reading the stored copy.
- The attestation member bound (1 MiB) stays; no bound is raised.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No requirement changes: the record's evidence binding (coordinates, replacement,
plan digest) is the same; only the redundant plan copy is dropped.

## Impact

`src/ethos/adapters/mutation/accepted/signature.py`,
`src/ethos/adapters/repo/commit/signature.py`, `src/ethos/adapters/repo/commit/repaired.py`,
and their tests. A retried repair after this change writes a RESULT close to the
ATTEMPT's size and fits under the bound. Records already written with a plan stay valid.
