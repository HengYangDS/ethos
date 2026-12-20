# Tasks

## 1. Module-layout imports

- [ ] 1.1 Remove the `ACCEPTED_RESTORE` alias in `ref_move_policy.py` and rename `_record` to
      `restore_record` in `ethos.adapters.mutation.accepted.restore` with its callers updated. Done
      when the `module-layout` gate reports no violation for these paths and
      `tests/unit/mutation/test_accepted_restore.py` passes.
