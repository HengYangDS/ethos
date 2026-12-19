# Tasks

## 1. Name the differing fields

- [x] 1.1 Add `differing_fields` and `refuse_stale_request` to the merge effect, and refuse through
      them at both `recognized_merge` sites; done when a mismatching record refuses
      `merge_request_stale:<fields>`. Done:
      `test_recovery_rejects_a_different_request_even_with_matching_lookup`.
- [x] 1.2 Route the continue preview and the replay check in the lane merge module through the same
      comparison; done when a changed `--subject` refuses `merge_request_stale:subject`. Done:
      `test_a_stale_merge_request_names_the_part_that_differs`.
- [x] 1.3 State the detail in the `merge_request_stale` row of the gap registry. Done:
      `src/ethos/contracts/codes/gaps.toml`; `tests/architecture/test_gap_registry.py` passes.

## 2. Verify

- [x] 2.1 A unit test of the effect asserts the named fields; a lifecycle test asserts the subject
      and the head cases through the public command. Done: both fail on `a37259a2b` and pass on the
      fix; the head case also fails with the head check removed.
- [x] 2.2 The lane's impacted tests, the architecture tests and the static checks pass. Done: the
      three merge test files (81 cases) and the 45 architecture test files on 2026-12-19.
