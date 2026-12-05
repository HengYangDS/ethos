# Proposal

## Why

The review fix `85e145015` reads the release word from the observed ref, so a repeat of a
released tagless request reports `unchanged` and applies nothing. An interrupted release reaches
the same ref reading for a different reason: the ref transaction already moved the release branch
to `head`, then the linked-worktree sync failed. The ref now reads `head`, so `applies` is false,
the preview reports `unchanged`, and an apply skips `_execute`: the pending worktree sync is never
completed and the stored transition Attestation is never replayed. The full proof on
`b811c96ff` blocks at `unit-architecture` on
`test_identity_transition_is_explicit_and_target_scoped[release-sync-loss]`, which expects
`ready_to_release` there.

The archived Change `release-unchanged-result` requires both halves: a repeat of a released tagless
request reports `unchanged` and applies nothing, and an interrupted release keeps pending linked
worktree synchronization explicit. The implementation currently reads the first half only.

## What Changes

- `src/ethos/adapters/repo/git_ref_worktrees.py` gains `worktree_sync_pending(paths, head)`, which
  names whether a linked worktree's index still trails one released tree.
- `src/ethos/adapters/mutation/accepted/release.py` counts that pending state as remaining effect
  work when the selection moves the release ref, so an interrupted release reports
  `ready_to_release` and its recovery apply runs `_execute`.
- `tests/unit/cli/land/test_identity.py` replaces its repeated-apply control for a tagless release
  with the archived scenario's held-repeat contract: the repeat reports `pass`/`unchanged`, carries
  no Attestation, and leaves the single original Attestation in place.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The change restores compliance with the archived `repository-governance` scenario
`Interrupted or repeated release`; no requirement text changes.

## Impact

One new read predicate, one condition and its comment in `promote_release`, one test assertion,
and the decision-density pin for `promote_release` if the added condition raises its score.
