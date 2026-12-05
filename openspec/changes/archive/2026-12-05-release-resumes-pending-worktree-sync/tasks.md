# Tasks

## 1. Confirm the failure

- [x] 1.1 Reproduce the red: `pytest
      "tests/unit/cli/land/test_identity.py::test_identity_transition_is_explicit_and_target_scoped[release-sync-loss]"`
      fails at the preview's state word (`unchanged` where `ready_to_release` is required).

## 2. Fix the release word and its recovery

- [x] 2.1 Add `worktree_sync_pending(paths, head)` to
      `src/ethos/adapters/repo/git_ref_worktrees.py`. Done when it answers `pending`, the empty
      string, or `worktree_status_unreadable`, and nothing else.
- [x] 2.2 Count a pending linked worktree as remaining effect work in `promote_release` when
      `selection.changes_ref` holds, and refuse `release_worktree_status_unreadable` for an
      unreadable index. Done when the interrupted column reports `ready_to_release` and its apply
      completes the sync with the original Attestation id.
- [x] 2.3 Admit an index at either release object in `_observe` through `worktree_index_gap`. Done
      when one synced worktree beside one trailing worktree previews `ready_to_release` and resumes.

## 3. Keep the held evidence and the existing control

- [x] 3.1 Return the stored Attestation on a held repeat through `_held_attestation`. Done when the
      repeat reports `pass`/`unchanged`, applies nothing, and carries the original Attestation id;
      the identity repeat control keeps its id comparison.
- [x] 3.2 Align the pinned repeat in `tests/unit/cli/land/test_release.py` with that id comparison.

## 4. Verify

- [x] 4.1 `pytest tests/unit/cli/land/test_identity.py tests/unit/cli/land/test_release.py`
      passes, including `test_a_partially_synced_release_resumes_its_remaining_worktree`.
- [x] 4.2 The decision-density baseline is re-pinned for `promote_release` if its score moved;
      `pytest tests/architecture/test_decision_density.py` passes.
- [x] 4.3 `openspec validate release-resumes-pending-worktree-sync --strict` passes.
- [x] 4.4 The review's sixth-finding state is recorded in
      `defects/release-ref-moved-outside-ethos.md`.
