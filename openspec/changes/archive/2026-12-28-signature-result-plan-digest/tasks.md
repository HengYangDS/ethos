# Tasks

## 1. Stop storing the plan copy in the signature RESULT

- [x] 1.1 In `src/ethos/adapters/mutation/accepted/signature.py`, stop passing `plan=` to
      `repair_record(RESULT, ...)`; keep `plan_digest=plan.digest`. Done when a new
      RESULT's payload body has no `plan` key and the existing repair tests pass.
      Evidence: committed at `dbd99c74e`; `test_signature_repair.py` 44 passed.
- [x] 1.2 In `validate_signature_result` (`src/ethos/adapters/repo/commit/signature.py`)
      and `completed_signature_repair` (`src/ethos/adapters/repo/commit/repaired.py`),
      recompile the plan and check the digests; accept an old record with a stored plan
      only when it equals the recompiled plan. Done when the tamper tests pass with the
      digest cases and a record without `plan` validates. Evidence: committed at
      `dbd99c74e`; tamper fields `plan_digest`, `plan_digest_body`, `plan_stored` pass at
      both boundaries.
- [x] 1.3 Add a test that a RESULT issued by the repair has no `plan` copy and a tampered
      `plan_digest` is refused with `signature_repair_plan_mismatch`; and that an old
      record carrying the plan still validates. Done when both tests pass. Evidence:
      committed at `dbd99c74e`:
      `test_repair_result_stores_the_plan_digest_without_the_plan_copy` and
      `test_repair_accepts_an_old_result_that_carries_the_plan`.
- [x] 1.4 Pass the full precheck at the committed head. Done when the precheck passes
      with no finding. Evidence: `srpd-pc1` passed at `0160a0b3f` (tree `1255d5a6e97e`; 91 of
      582 test files, 1306 passed, 1 skipped, 838.61 s, 0 findings; admitted 06:33:08,
      released 06:50:17).

## Workflow follow-up

- Archive, prove, publish, land and retire with the lane that carries this Change.
