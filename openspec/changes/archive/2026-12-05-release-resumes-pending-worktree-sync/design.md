# Design

## Context

`promote_release` reads the observed release ref and asks `_Selection.applies(observed)`: a tagless
selection applies unless the ref already names `head`. An interrupted release leaves exactly that
reading behind, because `_execute` runs the ref transaction first and the linked-worktree sync
after it.

`_observe` cannot tell the two states apart:

- A worktree whose sync never ran has its index at `previous` and its symbolic HEAD following the
  moved ref, so `current_tracked_head(path)` already equals `ref_head` and
  `_worktree_content_gap(path, previous)` reads the index against `previous` and finds it clean.
- A worktree whose sync completed has its index at `head`; the first gap reads a mismatch against
  `previous`, and the previous erase recomputed that gap against `head` alone. One synced worktree
  beside one trailing worktree therefore refused as `release_worktree_index_mismatch`, even though
  the per-path sync handles each of them.

Only the index position distinguishes a pending release from a completed one.

## Goals / Non-Goals

Goals:

- An interrupted release reports `ready_to_release`, and its apply completes the sync and reuses
  the stored plan and Attestation.
- The same holds when two linked worktrees are partly synced: the release ref already moved, and
  the remaining sync is the same work.
- A completed repeat of a tagless release still reports `unchanged` and applies nothing; it still
  reports the Attestation it already holds, as the archived scenario's "observes exact refs and
  evidence before replay" requires.
- One predicate names the pending state; the preview and the apply read the same one.

Non-Goals:

- Changing what the release effect does, or the words `released`, `ready_to_release` and
  `unchanged` themselves.
- A new fixture for the interrupted state: the identity matrix's `release-sync-loss` column already
  interrupts the real sync, asserts the pending gap, and drives recovery end to end. The added
  release test reuses `accepted_release_fixture` for the partly synced shape.

## Decisions

1. **Name the pending state as "the linked worktree's index still trails `head`".**
   - **Rests on:** `git diff-index --cached --quiet head` answers exactly the question "did the
     sync run", because the failure happens before `read-tree` moves the index and the success
     moves it to `head`. `_observe` has already refused dirty or unreadable worktrees by then. The
     answer is three-way: `pending`, the empty string, or `worktree_status_unreadable`. The last
     refuses as `release_worktree_status_unreadable` instead of promising a continuation it cannot
     run; the registered `release_` family names the word.
   - **Considered:** treating a stored plan as pending work. Rejected: a completed repeat has a
     stored plan too, and the scenario requires it to apply nothing.
   - **Considered:** comparing working-tree content rather than the index. Rejected: uncommitted
     user work in a synced worktree is already refused as `worktree_dirty`, and a content compare
     would report a completed release as pending for a state the sync must not touch.
   - **Cost:** one small reader in `git_ref_worktrees.py` beside `worktree_sync_gap`.
2. **Count it only when the selection moves the release ref.**
   - **Rests on:** the aligned tagless scenario says validation succeeds and both calls report
     `unchanged`, regardless of worktree content, and a tag already counts as an applying effect.
   - **Cost:** one `selection.changes_ref` read in the existing `applies` line.
3. **Admit an index at either release object in the precondition.**
   - **Rests on:** after the ref moves, a linked index may name `previous` (its sync has not run)
     or `head` (its sync has); both are states the per-path sync already handles, recognizing one
     and applying the other. `worktree_index_gap` names only a third object as a stale binding,
     and `worktree_status_unreadable` still refuses.
   - **Considered:** leaving the mixed shape to its own Change. Rejected: the archived scenario's
     "pending linked worktree synchronization remains explicit" covers the shape, the refusal it
     produced named the wrong cause, and the repair is the same predicate read from the other side.
   - **Cost:** one reader and one condition in `_observe`.
4. **Report the held effect's evidence on a repeat.**
   - **Rests on:** the archived scenario says a repeat "reports `unchanged` … and applies nothing",
     and that ETHOS "observes exact refs and evidence before replay". The repeat therefore returns
     the single Attestation the stored request already holds, read through
     `git_effect_attestation.records`, and runs no effect. The identity matrix's repeat control
     compares that id with the first apply's, as it did before this Change; the pinned repeat in
     `test_release.py` compares the same id instead of requiring its absence.
   - **Considered:** a repeat that carries no Attestation. Rejected: it discards evidence the
     archived scenario tells ETHOS to observe.

## Review answers

One independent review read the whole change. Its six findings, and what answers each:

1. **A partly synced multi-worktree state refused with no recovery.** Fixed by decision 3. The new
   test `test_a_partially_synced_release_resumes_its_remaining_worktree` interrupts one of two
   linked syncs, reads `ready_to_release`, and finishes both worktrees.
2. **A failing index read counted as pending.** Fixed by decision 1's third answer: an unreadable
   index refuses `release_worktree_status_unreadable`.
3. **A same-tree release reads as completed.** Intended: `diff-index --cached head` answers by
   tree, so an empty or re-signed release leaves nothing for the worktree to do and `sync_worktree`
   would only recognize it. The interrupted state this Change repairs exists only across a tree
   change, and a held request applies nothing by contract, so no recognized sync is re-attested.
4. **A held repeat lost its evidence.** Fixed by decision 4.
5. **A release ref moved outside ETHOS promises a continuation that cannot run.** The preview
   reports `ready_to_release` and the apply refuses `git_effect_recovery_intent_missing`, because
   the ref names `head` while no ETHOS intent or Attestation exists. That is the base behaviour
   this Change restores; `release-unchanged-result` had reported `unchanged` instead, which was the
   evidence-free answer. Hardening the preview to read the recovery intent is its own change,
   recorded in `defects/release-ref-moved-outside-ethos.md`.
6. **A worktree reverted by hand after a completed release is re-readied.** If the index and the
   worktree both name `previous`, the tree is clean, the repeat sees pending work and applies the
   release it was asked for; if only the index was reverted, `worktree_dirty` refuses. Neither
   loses user work, and `read-tree` runs only on a clean worktree.

## Risks / Trade-offs

The precondition now admits any index that names a release object. A person who moves a linked
index back to `previous` on purpose will see the next release apply the sync the request names:
that is the requested effect, and it touches no uncommitted work. An index at any other object,
a dirty worktree, or an unreadable one still refuses before the ref moves.
