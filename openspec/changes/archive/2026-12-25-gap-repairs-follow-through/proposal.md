# Proposal

## Why

The full proof of `gap-repairs-reach-the-reader` at `5bd1b2c33` reported two gate failures that
the change's unit tests did not see:

- `import-boundaries`: `ethos.adapters.mutation.proof_validation` imported
  `remediation_data` from `ethos.application.proof.report`, and the adapters layer imports no
  application module.
- `module-layout`: `tests/unit/cli/test_proof_plan_repair.py` imported four underscore helpers
  from `tests/unit/cli/test_proof_command.py`, and a private symbol admits no other module.

## What Changes

- `remediation_data` leaves `ethos.application.proof.report` for
  `ethos.adapters.mutation.remediation.guidance`, which already owns `remediation_for_gaps`; the
  application callers import it from there as they import the hints.
- The four proof-command fixtures move to `tests/support/proof_command.py` under public names,
  as the other shared test fixtures live there; both proof-command test modules import them.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: the change repairs a module boundary and a test fixture location.

## Impact

`src/ethos/application/proof/report.py`, `src/ethos/application/proof/operation.py`,
`src/ethos/adapters/mutation/proof_validation.py`,
`src/ethos/adapters/mutation/remediation/guidance.py`, `tests/support/proof_command.py`,
`tests/unit/cli/test_proof_command.py` and `tests/unit/cli/test_proof_plan_repair.py`.
