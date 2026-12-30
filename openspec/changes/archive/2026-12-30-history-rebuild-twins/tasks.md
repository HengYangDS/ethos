# Tasks

## 1. Verification accepts many-to-one pairs

- [x] 1.1 Remove the injectivity clause from `_require_conserved` in `rebuild/verification.py`,
      keeping per-pair conservation and `rebuild_pair_not_conserved` for a pair that is not
      conserved. Evidence: `verification.py` `_require_conserved` checks only per-pair lines.
- [x] 1.2 Add tests: two originals rebuilding to one object are accepted by verification; an
      unconserved pair still refuses. Evidence: the twins test in
      `tests/unit/mutation/test_history_rebuild.py`; the author and parent cases of
      `test_verification_takes_no_result_on_its_word` still refuse.

## 2. Readiness reports merged twins

- [x] 2.1 Report the count of rebuilt objects with more than one original (`merged_twins`) in
      the readiness report from the planned rewrite, naming no value and writing nothing.
      Evidence: `readiness.py` `_merged_twins` over `objects.planned_images`.
- [x] 2.2 Add a readiness test that reports the twin count and writes nothing. Evidence:
      `test_readiness_reports_merged_twins_and_writes_nothing` in
      `tests/unit/adapters/repo/commit/rebuild/test_readiness.py`.

## 3. Deterministic reader original

- [x] 3.1 Make `_rebuilt_relation` choose the smallest original ID among originals that map to
      the new object. Evidence: `repaired.py` `_rebuilt_relation` uses `min(..., default="")`.
- [x] 3.2 Add a test that the reader returns the smallest original whatever the pair order.
      Evidence: the twins test asserts that `completed_signature_repair` names the smaller of
      the two originals.

## 4. Verification

- [x] 4.1 Run the focused rebuild and repair tests, ruff, arch tests and the lane precheck.
      Evidence: `test_history_rebuild.py` and `test_readiness.py` 86 passed; rebuild, repair
      chain and closure suites 211 passed; ruff clean; arch tests 45 files all passed.
