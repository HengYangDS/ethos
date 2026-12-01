# Proposal

## Why

A governed repository that declares an `accepted_ff` release mirror cannot close out a Work Lane
when its release branch stands at a commit made before the adoption and the accepted branch does
not descend from that commit. Two accepted requirements meet there:

- "Accepted closeout creates an absent release mirror" refuses the closeout while the release
  branch is not an ancestor of the candidate head (`release_mirror_diverged`). So the candidate
  merges the release branch.
- The closeout then fast-forwards the accepted branch and the mirror to the candidate head in one
  ref transaction. "A pre-adoption pre-state is read under the accepted identity" lends the
  accepted identity only to a pre-state from which the accepted branch's head descends. The head
  before the transaction does not descend from the mirror's pre-state; the head to which the same
  transaction fast-forwards the branch does. The closeout is refused with
  `repository_historical_identity_invalid:.ethos/profile.toml`.

Without the merge the first refusal holds, with it the second. A repository that declares no
mirror reaches the same end state in two closeouts, the accepted branch first and the mirror in
the next one; the mirror policy is read from the accepted head before the effect, so a repository
that already declares the mirror cannot take that order. One governed repository met this on
2026-12-01, and no supported command closes out a repository of this shape.

## What Changes

- A current effect that itself fast-forwards the accepted branch lends the accepted identity to a
  pre-state in whose complete history no commit carries the repository profile, when the head that
  the effect fast-forwards the branch to descends from that pre-state. The identity is the one of
  the head at which the accepted branch stands before the effect, and every other revision of the
  effect must still agree with it.
- The rule reads the effect, not the mirror: it holds for the pre-state of any ref, and for an
  accepted branch under its standard name or under the legacy name that the committed table gives.
  An effect that replaces the accepted branch instead of fast-forwarding it lends nothing, and a
  recorded effect is read as before, by the accepted head at the time of reading.
- One function answers the accepted line's ref and its head.
- Requirement texts, all in `repository-governance`: one requirement with one scenario is added,
  and one scenario clause changes in each of two accepted requirements. No accepted requirement
  body changes.
- Two known defect entries: the closeout refusal that this Change repairs, and the refusal of a
  proposal ref whose Lane merged a peer's release-branch history that holds unsigned commits,
  which this Change leaves open.

Not breaking: the product admits one case that it refuses today, and refuses nothing that it
admits today.

Out of scope: the push of a proposal ref that carries a peer's release-branch history; the
signature repair of the governed repositories; any replacement of a Forge's history; the repair of
a release mirror by hand.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: one requirement added, two modified in one scenario clause each.

## Impact

- Code: `src/ethos/adapters/repo/git_effect_observation.py` (which pre-states an effect lends the
  accepted identity to) and `src/ethos/adapters/repo/profile.py` (the accepted line's ref and
  head).
- Tests: one new module under `tests/unit/mutation/`.
- Documents: two known defect entries and the changelog.
- Governed repositories: none must change. A repository of the shape above closes out once its
  candidate holds the release branch's history; what that history holds is judged where a merge
  and a publication judge it today.
