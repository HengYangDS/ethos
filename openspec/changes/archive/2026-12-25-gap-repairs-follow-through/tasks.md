# Tasks

## 1. The layer boundary

- [x] 1.1 Move `remediation_data` into `ethos.adapters.mutation.remediation.guidance` and
      import it there from the application and adapter callers.

## 2. The shared fixtures

- [x] 2.1 Move the proof-command fixtures into `tests/support/proof_command.py` under public
      names, and import them from both proof-command test modules.

## 3. Verification

- [x] 3.1 `lint-imports` reports "Contracts: 4 kept, 0 broken" and the module-layout provider
      reports `pass` with no gaps on the lane checkout.
- [x] 3.2 The affected unit tests pass under pytest.

## Workflow follow-up

- Review, archive, prove, publish, land and retire with the lane that carries this Change.
