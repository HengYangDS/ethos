# Design

## Context

`resolve_git_effect_repository` resolves one repository identity across every revision that a Git
effect names. A pre-state made before the adoption carries no profile and so no identity of its
own. `_effect_identities` lends it the accepted identity when `predates_adoption` holds: no commit
of its complete history carries the profile, and the accepted line's head descends from it. The
accepted line's head is read once, as it stands before the effect.

An accepted closeout under a declared `accepted_ff` mirror moves the accepted branch and the
release branch to the candidate head in one ref transaction. When the release branch stands at a
pre-adoption commit that the accepted branch does not descend from, the candidate must merge it,
because the mirror policy refuses a release branch that is not an ancestor of the candidate. The
accepted head before the transaction then does not descend from the mirror's pre-state, and the
identity reading refuses the closeout. The head that the same transaction gives the accepted
branch does descend from it.

The owner decided the requirement texts on 2026-12-01.

## Goals / Non-Goals

Goals:

- A repository of this shape closes out through the product.
- Every effect that is admitted today is read as it is today.
- The refusals of the accepted requirement stay: a pre-state whose history carried the profile, a
  history too shallow to show that it never did, and a pre-state that neither the accepted head
  nor the head of the effect's own fast-forward descends from.

Non-Goals:

- A rule for the release mirror alone. The identity reading is one function for every effect, a
  raw ref transaction that the hook admits included.
- The push of a proposal ref whose Lane merged a peer's release-branch history that holds unsigned
  commits. It is refused today and stays refused; a known defect entry records it.
- Repairing a release branch by hand, or any replacement of a Forge's history.

## Decisions

**The effect's own fast-forward counts as the accepted line.** `_lent_prestates` reads the
accepted line at its head before the effect and, when the effect updates the line's ref to a
revision that it produces, also at that revision. A pre-state that the second head descends from
joins the accepted line in the same transaction, as it would in a second one.

**Only a fast-forward.** The second head counts only when it descends from the accepted head
before the effect. A second prototype took every produced head on the line's ref; an independent
reading found that an effect which replaces the accepted branch with a head over the pre-state
would then borrow the identity of the line that it leaves. A case of the test module holds the
refusal.

**The identity is the one before the effect.** The lent identity is read from the accepted head
before the effect, and that head joins the reading, so every identity of the effect still has to
agree with the accepted one. The effect cannot lend an identity that it brings itself.

**A recorded effect is read as before.** A recorded effect produces nothing in this reading, so
the question whether a pre-state is on the accepted line is put to the accepted head at the time
of reading, and the identity comes from the head recorded with the effect. The record of such a
closeout is therefore refused before it is applied and verifiable after, for as long as the
accepted head still descends from the pre-state.

**One resolver names the accepted line.** `accepted_line` returns the line's ref and its head, the
standard name first and otherwise the legacy name of the committed branch-role table;
`accepted_line_head` is its second element. The effect reading needs the ref to find the effect's
own update, and takes it from the resolver that already decides which branch is the accepted one,
so a legacy accepted name is covered and the observation module learns no branch policy.

**The rule stands in a requirement of its own.** OpenSpec's strict validation refuses a
requirement whose body passes 500 characters, and the accepted body with one more sentence
had 809 of them. The added requirement leaves both accepted bodies as they are; one scenario
clause in each names the second head, so that neither contradicts the added rule.

Alternatives not taken: an exemption inside the closeout (a second place that decides identity,
and the hook would still read the same transaction through the general function); reading the
mirror policy after the accepted branch moved, in two transactions (the closeout is one ref
transaction by its accepted requirement); deleting the release branch by hand so that the closeout
creates it (the reference hook refuses the deletion, and a bypass is not a supported path).

## Risks / Trade-offs

- **The rule is general.** Any current effect that fast-forwards the accepted branch over a
  pre-adoption pre-state now resolves an identity where it was refused. Of the effects that the
  product issues, the closeout under a declared mirror is the one that meets the condition: a
  signature repair replaces refs, which is no fast-forward, and a role rename moves no ref to a
  new commit. Every other admission of those refs is unchanged; the identity reading is one
  refusal among several.
- **Which head lends is not shown by a test.** In a fixture every commit carries one identity, and
  without an identity transition a produced head of another identity is refused under either
  reading. The choice is stated here and in the function's own description.
- **A plan that declares the repository pre-state absent** is a second path on which a pre-state
  without an identity does not refuse. Only the retirement of a Work Lane's refs writes that
  policy, and its effect deletes the one retired ref, so no operation of the product moves a
  branch under it; the identity reading itself does not ask for a deletion. It is unchanged, and
  a case of the test module shows what the reading answers for the release branch.
- **The candidate then holds the release branch's history.** What that history contains, unsigned
  commits included, is judged where a merge and a publication judge it today, and enters the
  accepted branch with the closeout.
- **One more requirement in a large capability.** `repository-governance` grows by one
  requirement; no accepted text is removed.
