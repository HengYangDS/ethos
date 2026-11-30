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

**The Lane's head declares the peers.** `peer_accepted_refs` reads the publication declaration from
the commit at the Lane's head, not from the worktree, and judges the file that a peer's
`ci_surface` names in that commit's tree: `committed_path_state` is handed to
`publication_topology`, whose other callers keep the worktree. While a merge is pending, the
worktree holds the merge result, so a declaration read there can come from the history that the
merge brings: an unsigned commit could name its own remote as a peer and exempt itself. The model
review of this lane found that in the first form of the change. In the first repair it found that
the named file was still looked for in the worktree, where merged history could bring it and clear
a gap, or remove it and make a merge that was admitted at its start fail at its continuation.
Cases of the test module hold both. A Lane that needs another peer commits the declaration first,
as a change that is judged.

**A declaration that does not read admits no peer ref.** `peer_accepted_refs` returns nothing while
the publication topology reports a gap and when the release declaration does not decode as text or
does not parse; a declaration that the commit does not hold names no peer. The branch-role reader
that the merge already uses treats an unparseable declaration as empty, so the continuation must
not start to fail there: with no peer ref, the merge behaves as it does today. A Git process that
cannot run is not read as a declaration: its error reaches the merge command, which reports the
state as unknown.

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
- **The declaration is read at the Lane's head.** A Lane that commits a changed declaration is
  judged by it from its next merge on; the push to the peer's accepted branch still refuses what
  the peer does not hold. A changed declaration can also arrive inside the accepted history of a
  peer: once that merge is applied, the Lane's head holds it, and a peer that it adds counts when
  the checkout configures a Git remote of that name. When an applied merge is acknowledged a second
  time, or its interrupted effect is previewed for recovery, the head is the merge commit, so the
  source rule reads the merged declaration, as it already reads the merged branch roles for a Work
  Lane source. No range is judged again on those two paths, so nothing is exempted there; when the
  merged history removed the peer from the declaration, that acknowledgement is refused.
- **A link is not a regular file in a commit's tree.** The worktree reading follows a symbolic link
  to its file; the reading at a commit does not. A declaration whose CI file is a link admits no
  peer ref. For every other path that the worktree reading judges the two agree: the commit is
  asked with literal pathspecs for the one named entry, a path that is the root is no regular file
  without a listing of the tree, and a case of the test module compares the readings. A value with
  a NUL byte is missing at a commit; the worktree reading raises on it today, outside this change.
- **A branch that lacks the history.** A repository that merges the unsigned accepted history of
  one peer is refused where a branch that lacks it is judged: another peer's accepted branch, and a
  release branch that is behind, that of the same peer included. The proof's commit-range gate
  judges both branches of every configured peer, so a proof that runs that gate refuses until the
  branch holds the history or the history is signed again; a case of the test module holds this.
  It is the independence of the peers and of their branches, stated as a scenario so that it is
  not read as a defect.
- **A Lane then holds commits without a trusted signature**, as the peer's accepted branch already
  does. The signature repair of that history is separate work.
