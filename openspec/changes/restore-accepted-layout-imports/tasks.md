# Tasks

## 1. Module-layout imports

- [x] 1.1 Remove the `ACCEPTED_RESTORE` alias in `ref_move_policy.py` and rename `_record` to
      `restore_record` in `ethos.adapters.mutation.accepted.restore` with its callers updated. Done
      when the `module-layout` gate reports no violation for these paths and
      `tests/unit/mutation/test_accepted_restore.py` passes (13 passed). Evidence: `prove --readiness`
      passed the `module-layout` gate at `6458dfe61`.

## 2. Decision density

- [ ] 2.1 Extract `_plan_effects` and `_worktrees_pending` from `applied_restore` and
      `_candidate_accepted_heads` from `accepted_provenance_heads` so both score at or below the
      threshold. Done when `tests/architecture/test_decision_density.py` passes and the
      accepted-restore tests pass (93 passed). Evidence: complexipy reports both helpers at or
      below 12 and the two functions below 15.
