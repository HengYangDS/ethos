# Proposal

## Why

An adopter's new proposal ref cannot publish history that its own remote's release branch already
holds. Read on 2026-12-05 under ETHOS 0.2.0-beta.12, in the adopter repository `dmgr`: its release
branch `main` and its remote `origin/main` hold 13 commits — CI backports of 2026-09-29 to
2026-10-02, merged through the forge straight into `main` — that the accepted branch `dev` never
received, six of them unsigned. The candidate contains all 13 through the lane's own merge of the
forge's release branch (`748611f8a`), and `dev` descends from none of them. A probe of a new
proposal ref for that candidate refuses six of the introduced commits with
`commit_signature_missing` and with `commit_subject_invalid` where a subject leaves the grammar,
although the remote's release branch holds every one of those commits.

The repository records the same refusal as the defect
`proposal-ref-refused-for-merged-release-history` (`state = "open"`, `since = "v0.2.0-beta.12"`,
reproduced in a fixture on 2026-12-01) and names its cause: the range of a new proposal ref is
counted from the remote's accepted branch.

The accepted requirements say that every introduced commit carries an SSH signature. Only the
requirement `Commit policy applies to exact introduced commit ranges` defines what *introduced*
means (read 2026-12-05: `openspec/specs/repository-governance/spec.md` 2835-2840; the phrase "every
introduced commit" at 242, 249, 270 and 3417-3441 inherits that definition). An exemption stated
beside that definition would leave the signature requirements literally true of the same commits
and leave the spec holding two answers. This Change repairs the definition where the term is owned,
for a new proposal ref, and leaves every other sharing of the term intact.

This is one of two refusals that `dmgr` met at one closeout. The other — the identity reading of
the release pre-state — ships in `v0.2.0-beta.13` (commit `d3ada972d`), and its defect entry
`closeout-refuses-pre-adoption-release-mirror` is closed there. The Change
`fast-forward-prestate-identity`, which delivered it, states in its own text that the proposal
refusal "is refused today and stays refused" there; that sentence is out of date on this point, and
its task 2.3 records the proposal entry `open` only when it is absent. This Change delivers the
proposal half, which no release carries.

## What Changes

- `repository-governance`, requirement `Commit policy applies to exact introduced commit ranges`:
  its body defines an introduced commit and adds the second exclusion — for a new proposal ref, a
  commit the declared remote's release branch reaches is not introduced and is not revalidated.
- The scenario `A new proposal ref has a trusted accepted baseline` names the exclusion in its
  validation clause; two scenarios are added: a new proposal ref that includes published
  release-line commits, and a commit that no ref of the remote reaches, still enforced.
- No requirement is added. No other requirement's text changes.

Not changed: an existing ref's range, the ancestry requirement on the trusted baseline with its two
documented exceptions, the mirror semantics, the identity reading and the closeout, enforcement for
commits that no ref of the declared remote reaches, and any published commit or ref.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: one accepted requirement's body and one scenario clause amended; two
  scenarios added.

## Impact

- Code: `src/ethos/adapters/repo/commit/integration.py` — a creating update of a proposal ref gains
  the release branch as an additional exclusion beside its baseline, whichever baseline path it
  takes, and its report names that commit as `release_exclusion`;
  `src/ethos/adapters/repo/commit/admission.py` then sees the narrower range.
  `src/ethos/adapters/admission/publication.py` narrows a refused probe's read-only `git log` to the
  same exclusion. `policy.release_branch` already exists
  (`src/ethos/contracts/branch/roles.py:83`).
- Tests: `tests/unit/adapters/repo/commit/test_release_exclusion.py`, with the conditions named in
  task 2.1, including an existing proposal ref whose range stays as it is; the commit-range fixtures
  it shares with `test_admission.py` move to `support.py` in the same package.
- First consumer: the adopter `dmgr`. Its Change `release-line-reconciliation` task 3.3 previews
  the publication under a release that carries this Change.
- Closes the defect entry `proposal-ref-refused-for-merged-release-history` when a release carries
  this Change. The neighbouring entry `forge-accepted-history-with-foreign-unsigned-commits` covers
  the accepted branch's own catch-up and stays open.
- History stays as published: no rewrite, no re-signature, no force push. Whether a forge protects
  its release branch is the adopting owner's decision, not this Change's.
- Rollback: revert the commit; the refusal returns exactly as it is today.

Owner: the repository owner. Next action: the design's tasks. Read again: when its proof runs, and
when the adopter's Change reads its acceptance.
