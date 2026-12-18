# Design

## Context

See proposal.md - Why. Both defects sit on the same semantic seam: what a completed signature
repair says about the old objects it superseded.

- `observe_history_repair_mapping` derives the exact old-to-new mapping by walking both heads
  from the affected set backwards. It preloads payloads only for the affected set and the
  commits `rev-list new ^old` reports. A replacement object that is already reachable from
  `old` (a previous repair reused by the new one) is in neither set, so the walk stops on its
  own missing payload.
- Commit range admission (`commit_range_admission_report`) checks the introduced commits of a
  proposed ref update against the base and candidate policies. A merge of the repaired accepted
  head into a lane built on the pre-repair history introduces only the merge commit: the lane
  head is the range baseline and hides the superseded commits behind it. The merge is admitted,
  and the superseded objects return to accepted history at closeout.

## Goals / Non-Goals

**Goals:** the history-repair walk accepts a mapped replacement that already exists and equals
its expected payload, keeping every other equality, completeness and trust check; commit range
admission refuses a proposed history that contains an object a completed repair superseded,
naming the superseded commit; regression tests fail on the current head and pass after.

**Non-Goals:** automatic re-mapping of a lane onto a repaired history; a new `defects/` entry
for plain in-lane merges; changes to the repair transaction, plan or attestation shape; changes
to how accepted-content publication is admitted.

## Decisions

- **Payload on demand, one map.** In `observe_history_repair_mapping`, when a walk needs the
  payload of a commit not yet loaded, read that one commit object and store it in the same
  `payloads` map. The following payload equality check (`actual == expected`) is unchanged, so
  only the exact expected payload is accepted; a missing object still fails when it is read.
  This removes the gap only where the object exists and matches; no full-history `rev-list` is
  added.
- **One rule at the range owner.** `superseded_history_gaps(root, proposed_commit, introduced=...)`
  lives in `signature.py` beside the completed repair evidence it reads, and
  `_admitted_range` calls it in `integration.py`. It selects the
  `effect:commit-signature` attestations, takes each repair's corrected commits (the
  `coordinates.history.corrections` keys, or `coordinates.old` for an identity repair without
  history), and asks whether any is an ancestor of the proposed commit. That probe is `ancestry`
  in `git.py`, which tells a reachable commit (exit 0), a non-ancestor (exit 1) and an unanswered
  probe (any other exit) apart; `is_ancestor` is the boolean view of it for existing callers. An
  unanswered probe keeps the repair suspected. Only when one is does it validate the repair
  through `completed_signature_repair`, then intersect every mapping key with the range's own
  `_introduced_commit_revisions` walk (`integration_baseline`, the repaired old baseline,
  `release_exclusion`, `accepted_history`), which `_admitted_range` computes once and passes as
  `introduced`; the helper has no walk of its own, so a failed walk cannot read as an empty
  answer. The gap is `commit_range_superseded_history:<commit>`; it joins the range's policy and
  trust gaps rather than replacing them, and when the range walk and the policy compile both fail
  the block names both diagnostics. It runs at the start of `_admitted_range`, before the
  repaired-history shortcut, so it covers the merge continue, the push hook, publication and the
  commit-ranges gate alike.
- **Only newly introduced superseded objects are refused.** A peer that still advertises a
  mapped old object as its baseline already holds that object: the accepted spec lets the
  verified replacement tip own forward validation while the peer's old OID stays the CAS
  precondition, and the old object sits in an accepted prefix, so it is not introduced. The
  defect is the opposite case: the accepted baseline already carries the repair and the proposal
  re-imports the superseded object (DDWG: repaired `dev`, the lane still on `aa62305a`), which
  GitHub refuses as a new unverifiable commit.
- **Why the correction keys suffice for suspicion.** Every affected old object is either a
  corrected commit or a descendant of one along the old history; a proposed head that reaches
  any affected object therefore reaches the corrected commit itself. Testing those keys avoids
  scanning the whole history before validating a repair; the report then covers every mapping
  key, including superseded descendants whose corrected ancestor sits in an accepted prefix.
- **Cost stays where repairs are, and one walk answers every key.** A repository without a
  signature-repair attestation reads the attestation set and returns; a repository with one
  pays `ancestry` per corrected commit per check, the range's one
  `_introduced_commit_revisions` walk (shared with the superseded check, not repeated), and
  `completed_signature_repair` only when a corrected commit is in the proposed ancestry or the
  probe cannot answer. The mapping keys meet the walk's set by membership, so the per-key,
  per-prefix `merge-base` launches of the first draft are gone. A failed walk blocks the range
  with `commit_range_unreadable` before either the superseded check or the repaired-history
  shortcut can pass, and it is reported beside a policy compile failure when both occur;
  `superseded_history_gaps` takes the range's `introduced` set and runs no walk of its own.
- **No spec delta.** The rule restores the existing repair and commit-range contracts; the
  Change sets `skip_specs`.

## Risks / Trade-offs

- A repository that keeps an old pre-repair branch and proposes it again is refused; the
  recovery is to rebase onto the repaired accepted history, which is what the repair intended.
- The refusal fires at merge continue rather than at merge start; the staged merge state is
  left for the operator to abort or continue after rebasing. Tightening the preview step is
  left to a later change if it proves needed.
- `completed_signature_repair` validates the whole repair when a corrected commit is in the
  proposed ancestry; on the DDWG-sized repository that is one validation per refused operation
  and per accepted ancestry-bridge operation, never per check outside those ancestries.
