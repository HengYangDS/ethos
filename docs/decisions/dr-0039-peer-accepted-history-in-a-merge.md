---
subject: ethos:decision:peer-accepted-history-in-a-merge
role: decision
state: canonical
decision_id: DR-0039
decision_status: accepted
date: 2026-11-30
relations:
  current_owner: ../../openspec/specs/repository-transaction/spec.md
---

# DR-0039: A Lane Merge Does Not Judge Again the History That a Declared Peer Accepted

Purpose: record the owner's ruling on the commits that a Work Lane's merge brings from the accepted
branch of a declared publication peer, the conditions under which the product's merge command takes
such a branch, and what the ruling leaves as it was.

## Context

The repository paradigm asks for "a trusted SSH signature on every introduced commit". It does not
say whether a commit that a publication peer's accepted branch already holds is introduced when a
Work Lane merges that branch. Three of the product's four judgements of a commit range (publication,
the push hook and the commit-range gate of a proof) count from the peer's branch, so they do not
judge what the peer already holds. The merge continuation counted from the Lane's own head and
judged every commit of the second parent, and the merge command took a Work Lane ref alone as its
source. So no product command could take accepted history that holds a commit without a trusted
signature, such as the merge commits that a Forge creates for a merge request; the open defect
`forge-accepted-history-with-foreign-unsigned-commits` records it.

One governed repository met this on 2026-11-30: its peer's accepted branch was ahead of the local
one by commits of which some carry no signature, all under the owner's own identity, and its Lane
could not take them through the product.

## Decision

- **A merge does not count as introduced what a declared peer's accepted branch already holds.**
  Decided by the owner on 2026-11-30. The merge continuation judges every other commit that the
  merge brings as before.
- **The merge command takes such a branch as its source** by the tracking ref of the peer's
  accepted branch, when the publication declaration that the Lane's head holds before the merge
  reads and has no gap in that commit and the checkout configures that peer's Git remote. Which
  declared peers a checkout configures is the condition by which the commit-range gate of a proof
  already recognises a peer; the two now share one reader.
- **The rule looks at the commit, not at the source.** A merge from a Work Lane ref that brings a
  commit such a branch holds is admitted in the same way.
- **Each branch is still judged for itself.** History that one peer accepted is introduced to
  another peer whose accepted branch lacks it, and to any peer's release branch that lacks it.

## Alternatives Rejected

- Judging each commit of the peer's history at the merge. The owner decided against it: it would
  ask for a replacement of the Forge's history before a Lane could take it, and it would be the one
  judgement of the four that counts differently.
- Tying the exemption to the `--source-ref` option. The first prototype did; a continuation without
  the option then passed its preview and was refused at its effect.
- Admitting any tracking ref. An undeclared remote, a peer's other branches and a peer whose remote
  the checkout does not configure stay refused.

## Consequences and Boundary

The tracking ref is the checkout's own record of where the peer's branch was last seen. It can be
old, and a local process can move it. The same ref already decides the publication admission, the
proof's gate and the push of a new proposal ref. A push to a branch that the peer already has is
judged from the peer's real position, so a commit that the peer does not hold is refused there at
the latest.

The publication declaration is the one that the Lane's head commit holds, and a file that it names
is judged in that commit. During a pending merge the worktree holds the merge result, and a
declaration or a file read there could let the merged history declare the peer that exempts it or
clear a gap. A Lane that needs another peer commits the declaration first. A changed declaration
can also arrive inside the accepted history of a peer: once that merge is applied, the Lane's head
holds it, and a peer that it adds counts when the checkout configures a Git remote of that name.

A repository that merges the unsigned accepted history of one peer is refused where a branch that
lacks it is judged: another peer's accepted branch, and a release branch that is behind, that of
the same peer included. A proof that runs the commit-range gate refuses there until that branch
holds the history or the history is signed again.

A plain Git merge in a Lane does not judge signatures at all; that is unchanged and is recorded as
a known defect. The signature repair of the governed repositories stays a separate piece of work,
and each replacement of a Forge's history stays the owner's decision.

## Evidence and Revisit

Decided by the owner on 2026-11-30: the ruling, and that the governed repository goes on with a
plain merge until a release carries the command. The accepted sentence that changes and the
requirement that is added entered as he was shown them, each with its Chinese meaning. The readings,
the prototype's revisions and the mutants are in the design of the Change. Revisit when a repository
with two peers meets the refusal at the second peer, and when the signature repair of the governed
repositories is complete.
