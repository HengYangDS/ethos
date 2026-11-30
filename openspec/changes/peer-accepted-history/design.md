# Design

## Context

One function, `commit_range_admission_report`, judges which commits a head introduces and whether
each carries the shared grammar and a trusted signature. It has four callers. The publication
admission, the push hook and the commit-range gate of a proof pass a peer's position as the
baseline, so a commit that the peer already holds is outside the judged range. The merge
continuation passes the Lane's previous head, so it judges every commit of the merged parent.

The merge command's source rule admits a branch whose role is Work Lane and answers
`merge_source_ref_invalid` for anything else. The accepted branch advances only to the candidate's
head. So no product command brings into a Lane what only a peer's accepted branch holds, and a
plain `git merge`, which the commit hooks do not judge for signatures, is the only way.

The owner's ruling of 2026-11-30 (DR-0039) settles the reading of "introduced": what a declared
peer's accepted branch already holds is not introduced by the Lane that merges it.

## Goals / Non-Goals

Goals:

- The merge command takes a declared, configured peer's accepted branch as a source.
- The merge continuation and the other three judgements agree on what a peer already holds.
- Nothing that the merge admits today is refused.

Non-Goals:

- Judging a plain `git merge`. It would be a new refusal and is recorded as a known defect.
- Moving a local accepted branch to a peer's position.
- Probing the peer's real position before a merge. The merge is a local operation and a
  repository without a remote must keep working; the join for such a probe is the source rule.
- Repairing signatures.

## Decisions

**The rule is about the commit, not about the option.** `peer_accepted_history` returns the commits
at the tracking refs of the configured peers' accepted branches, and the continuation passes them
to the range judgement as history that is already accepted. A first prototype tied the exemption to
`--source-ref`; a continuation started without the option then passed its preview and was refused
at its effect, because preview and effect disagreed on the source. Judging the history removes the
disagreement and makes the rule the same for a Work Lane source that brings such a commit.

**A peer counts when it is declared and configured.** The commit-range gate of a proof already
recognises a peer by two conditions: the publication declaration names it, and `git remote` lists
its remote. The merge uses the same two, through one function (`configured_peer_remotes`) that the
gate now calls as well. A declared peer whose remote the checkout does not configure has no
tracking ref that the checkout itself fetched, so its ref is not taken.

**A declaration that does not read admits no peer ref.** `peer_accepted_refs` returns nothing while
the publication topology reports a gap and when the release declaration does not parse. The
branch-role reader that the merge already uses treats an unparseable declaration as empty, so the
continuation must not start to fail there: with no peer ref, the merge behaves as it does today.

**Only the accepted branch.** The source rule admits `refs/remotes/<peer remote>/<accepted branch>`
and no other tracking ref: a peer's release branch and its proposal branches are not history that
the peer accepted in this sense, and an undeclared remote is nobody's peer.

**Each peer judges for itself.** Nothing changes in the other three callers. A head that holds one
peer's accepted history is judged for another peer from that peer's own position, so the commits
are introduced there.

Alternatives not taken: judging the peer's history at the merge (the owner ruled against it); an
option that names the exempted range (a second source of the same fact as the declaration); a
separate command for peer history (the refresh boundary already owns merges).

## Risks / Trade-offs

- **The tracking ref is local state.** It is as old as the last fetch and a local process can move
  it. The publication admission, the proof's gate and the push of a new proposal ref already take
  the same ref as their baseline. A push to a branch that the peer already has is judged from the
  position that Git reports for the peer, so a commit that the peer does not hold is refused there
  at the latest. The merge is no weaker than the plain `git merge` that the hooks admit today.
- **The declaration is read from the worktree.** A Lane that changes the declaration is judged by
  the changed one, as the publication path reads it. The same push holds.
- **Two peers.** A repository that merges the unsigned accepted history of one peer is refused at
  the other's judgement until that history is signed again. That is the independence of the peers,
  stated as a scenario so that it is not read as a defect.
- **A Lane then holds commits without a trusted signature**, as the peer's accepted branch already
  does. The signature repair of that history is separate work.
