# Design

## Context

An accepted ref can stand at a local commit that no closeout produced. The
reference-transaction hook refuses every transition of an accepted ref that is not a fast-forward to
the candidate head, so `git reset` fails with `accepted_ref_move_not_fast_forward`, a revert keeps
the commit, and `land` only moves forward. The last accepted state that ETHOS itself attested is
still known: `accepted_provenance` in `adapters/repo/commit/provenance.py` walks a head back through
`completed_signature_repair` to the `effect:git-ref-update` Attestation whose plan policy has
`transition == "candidate.accept"`, and validates it.

Signature repair (`adapters/mutation/accepted/signature.py`) is the existing precedent for a
non-fast-forward exact move of an accepted ref: coordinates, one result Attestation that carries the
compiled plan and its digest, a ref intent under a dedicated operation, and a hook report that
admits only the move the record binds.

## Goals / Non-Goals

**Goals**

- Restore an unattested accepted ref to its last attested accepted head through one explicit,
  authorized command that reuses the Git effect executor, ref-intent admission and worktree sync.
- Keep the hook a positive contract: it admits the exact recorded restore move and continues to
  refuse every other move of the accepted ref.
- Report the unattested head being replaced so it can be recovered from Git history.

**Non-Goals**

- Restoring a remote accepted ref. The defect concerns an unpublished local commit; publication of a
  restored head is an extension point named below and is not built.
- Moving any ref other than the accepted ref, deleting the unattested commit, or rewriting history.
- Changing `land`, `repair-signature`, or the existing accepted-advance admission for any move that
  is not a restore.

## Decisions

**One dedicated command, `ethos lane restore-accepted`.** The request is `RestoreAcceptedRequest`
with `expect_head`, `apply` and `authorize`; the operations are `lane.restore-accepted.preview` and
`lane.restore-accepted.apply`, declared with `modes(...)`. Preview is read-only and names the next
apply command; apply requires `authorize`. Widening the hook to accept a bare reset would make every
non-fast-forward move admissible, so the restore is admitted only through its own record.

**Attested head selection reuses the provenance owner.** Candidate heads are the `desired` heads of
validated `candidate.accept` records for the accepted ref (`_accepted_head`'s coordinates, each
confirmed by `accepted_provenance`), together with heads that a completed signature repair chain
produces from one of them. The latest is chosen by the `issued_at` of its closing Attestation (the
repair result when repaired, otherwise the acceptance), ties broken by Attestation id. Refusals:

| Condition                                                                                         | Gap                                                                                                    |
| ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| The current accepted head has provenance                                                          | `accepted_head_already_attested`                                                                       |
| No attested accepted head exists                                                                  | `accepted_restore_no_attested_head`                                                                    |
| The accepted ref stands at neither `old` nor `attested`                                           | `accepted_restore_ref_drift`                                                                           |
| `--expect-head` names another head than the worktree's current head                               | `accepted_restore_head_mismatch`                                                                       |
| The root is not the accepted branch's checkout, the actor is absent, or apply lacks `--authorize` | `accepted_restore_accepted_root_required`, `accepted_restore_actor_required`, `authorization_required` |
| A worktree bound to the accepted branch fails `worktree_sync_gap`                                 | `accepted_restore_<gap>:<path>`                                                                        |

**Coordinates, plan and pre-effect record.** Coordinates carry the repository root, its common
directory and repository identity, `accepted_ref`, `candidate_ref`, `old` (the unattested head),
`attested`, the acceptance and repair Attestation ids, the actor, the policy SHA-256 and the bound
worktrees. The plan is compiled by
`compile_observed_git_effect` over `GitEffect(updates={accepted_ref: GitRefUpdate(expected=old,
desired=attested)})` with `head=old` and `policy={"operation": "accepted.restore", "actor": actor}`,
so the ref intent is recorded under operation `accepted.restore`. Before `execute_git_effect`, apply
records once one `effect:accepted-restore` Attestation (the shape of `effect:commit-signature`):
subject `accepted-restore:<digest of coordinates>`, payload `{coordinates, plan, plan_digest}`,
`plan_digest` set to the plan's digest. Apply recomputes the coordinates under a state lock and
requires the accepted ref to still stand at `old` (or already at `attested`, when an earlier
attempt completed the move before syncing worktrees). In that second case `applied_restore` finds
the validated `effect:accepted-restore` record whose `attested` is the current head, its single
`effect:git-ref-update` record, and a bound worktree that still fails the terminal
`worktree_sync_gap`; apply records nothing and runs only the remaining worktree syncs. When a
worktree sync fails after the move, the report blocks in state `partial_transition`, names
`accepted_restore_worktree_sync_failed:<path>`, and sets `next_action` to the resume apply with
`--expect-head` at the moved head.

**Hook admission.** `accepted_restore_ref_report` in `ref_move_policy.py` is chained in
`git_admission.ref_move_admission_report` beside `signature_repair_ref_report`, for every phase, and
in the installed reference-transaction hook's prepared-phase report
(`adapters/repo/hook/admission.py`), which decides protected-branch moves before `git_admission`.
When the ref intent's operation is not `accepted.restore` it returns `None` without consuming the
intent, so the existing accepted-advance and other reports still decide. When it is, the report
validates the one `effect:accepted-restore` record with the intent's `plan_digest` through
`validate_restore_result`: re-derives the coordinates, recompiles the plan, requires its update to
bind `(old, new)`, or the reversed pair only while no `effect:git-ref-update` record carries that
plan's digest, and reports pass with reason `accepted_restore_effect`. The reversed move is the
executor's compensation, which runs before its effect is persisted, so after the effect exists a
reversed move is refused rather than replayable without authorization. Any missing or mismatched
evidence is a block (`accepted_restore_effect_evidence_missing`,
`accepted_restore_effect_binding_invalid`), the names signature repair uses for the same checks.

**Worktrees.** Preview lists present worktrees bound to the accepted branch and runs
`worktree_sync_gap`; a gap refuses the preview as `accepted_restore_<gap>:<path>`. Apply calls
`sync_ref_worktrees` for each bound worktree after the ref move, and a sync that is not `synced` is
reported as `accepted_restore_worktree_sync_failed:<path>`, as signature repair reports its own.

**Attestation lifetime.** `effect:accepted-restore` joins `_RECORD_HOLDERS` in
`attestation_lifetime.py` with lifetime lineage `accepted:<attested>`, the same lineage as the
acceptance record it references. That lineage has no end condition: like every `accepted:` record,
it stays valid as an input to later maintenance releases.

**Extension point for remotes.** A remote accepted ref is restored by the same record joined to
publication: `push_admission_report`'s `topology_gaps` and the publication transition
(`publication_source_baseline`, `publication_ref_transition` state `repair`) would accept an
`effect:accepted-restore` whose `attested` is the pushed head. No part of that path is built here.

## Risks / Trade-offs

- The restore discards the unattested head from the accepted branch. The report names it as
  `previous_head`; Git keeps the commit reachable through the reflog until it is pruned. A worktree
  with uncommitted changes refuses instead of being overwritten.
- Choosing the wrong attested head when several exist. Selection is deterministic and reports the
  chosen Attestation id; every candidate has passed full `accepted_provenance` validation.
- A stale preview followed by an apply. Apply recomputes coordinates and refuses on
  `accepted_restore_head_mismatch`; the hook validates the record against the actual `(old, new)`.
- Compensation (the executor reversing the update) is admitted by the reversed-pair binding only
  while the plan has no `effect:git-ref-update` record; the accepted ref then returns to the
  unattested head it started from, which is where it was.
- A worktree sync failure after the ref moved leaves the ref restored and that worktree behind. The
  report names the resume command, and a rerun at the moved head finishes the sync without
  recording a second restore or effect.

## Migration Plan

None. The command is new, no existing record or ref changes shape, and the gap registry and generated
command reference are regenerated from their owners. `defects/accepted-ref-no-recovery-to-attested-head.md`
is closed in the same Change once the command is archived.
