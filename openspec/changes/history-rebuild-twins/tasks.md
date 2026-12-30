# Tasks

## 1. Verification accepts many-to-one pairs

- [ ] 1.1 Remove the injectivity clause from `_require_conserved` in `rebuild/verification.py`,
      keeping per-pair conservation and `rebuild_pair_not_conserved` for a pair that is not
      conserved.
- [ ] 1.2 Add tests: two originals rebuilding to one object are accepted by verification; an
      unconserved pair still refuses.

## 2. Readiness reports merged twins

- [ ] 2.1 Report the count of rebuilt objects with more than one original (`merged_twins`) in
      the readiness report from the planned rewrite, naming no value and writing nothing.
- [ ] 2.2 Add a readiness test that reports the twin count and writes nothing.

## 3. Deterministic reader original

- [ ] 3.1 Make `_rebuilt_relation` choose the smallest original ID among originals that map to
      the new object.
- [ ] 3.2 Add a test that the reader returns the smallest original whatever the pair order.

## 4. Verification

- [ ] 4.1 Run the focused rebuild and repair tests, ruff, arch tests and the lane precheck.
