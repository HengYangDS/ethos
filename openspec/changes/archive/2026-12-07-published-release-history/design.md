# Design

## Context

Read on 2026-12-05 under 0.2.0-beta.12; the changed texts validated under 0.2.0-beta.13.

A new proposal ref has no object on the remote, so its introduced range is counted from one
explicit trusted baseline: the declared remote's accepted ref (line 300 of
`src/ethos/adapters/repo/commit/integration.py`, source `declared_remote_accepted_ref`). The
adopter's candidate merged the remote's release branch, which the forge had advanced directly;
those commits are reachable from the candidate but not from the accepted ref, so the range holds
them, and six of them break the compiled policy.

| Fact (adopter `dmgr`, read 2026-12-05)   | Reading                                                                   |
| ---------------------------------------- | ------------------------------------------------------------------------- |
| Release branch `main`, and `origin/main` | 13 commits of 2026-09-29 to 2026-10-02 that `dev` never received          |
| Profile on those commits                 | none carries `.ethos/profile.toml`                                        |
| Signatures                               | six are unsigned                                                          |
| Reachability                             | all 13 reach the candidate through `748611f8a`; none reaches `origin/dev` |

The accepted specification states the obligation three times — "every introduced commit carries an
SSH signature" (`openspec/specs/repository-governance/spec.md` 238-245), the commit-and-hosted
verification policy (266-271), and review projection (3417-3441) — and states once that reuse
asserts no signature or later-policy compliance for pre-adoption history (3930-3951). The word
*introduced* is defined in exactly one place, the requirement `Commit policy applies to exact
introduced commit ranges` (2835-2840), and the other occurrences inherit that definition.

The other refusal of the same closeout — the identity reading of the release pre-state — belongs
to the Change `fast-forward-prestate-identity` and ships in `v0.2.0-beta.13` (`d3ada972d`). This
Change neither restates nor depends on that rule.

## Goals / Non-Goals

Goals:

- A new proposal ref over a candidate whose only policy-breaking commits are reachable from the
  declared remote's release branch is admitted.
- Every other introduced commit is validated in full, unchanged.

Non-Goals:

- The closeout's identity reading and the release mirror (shipped with `fast-forward-prestate-identity`).
- Admitting a commit that no ref of the declared remote reaches.
- Excluding release-branch history from an existing ref's range.
- Rewriting published history, re-signing it, or protecting a release branch on the forge.
- Changing the mirror semantics or the role of the accepted ref as the range's anchor.

## Decisions

### D1. The definition is repaired where the term is owned

**Rests on:** the three signature requirements quantify over *introduced* commits, and only the
range requirement defines the set. The repository's model-promotion rule
(`docs/governance/product-design-contract.md` 197-206) requires the smallest affected model
boundary to be promoted rather than an exception or a parallel truth added beside it.

**Considered:** (a) an added requirement beside the range requirement that exempts published
release-line commits — the first draft of this Change; (b) amending each of the three signature
requirements to name the exemption; (c) defining the term in its owner.

**Chosen because:** (a) leaves *introduced* wide, so "every introduced commit carries an SSH
signature" stays literally true of the very commits that are not checked, and the specification
would hold two answers; a reader cannot tell which one binds. (b) spreads one rule across four
owners, three of whose bodies sit near the validation limit, and each amendment would have to
repeat the definition. (c) changes one body, and every requirement that says "introduced" then
means the repaired set. The exemption is the definition of the set, not an exception to a rule.

**Scope:** every projection and probe of a **new** proposal ref — the local publication dry run
and the real pre-push transport alike. An existing ref keeps the accepted rule: its range is
counted from its remote head, and a rebase that reintroduces published release-line commits there
is still fully validated. Extending the exclusion to an existing ref is a possible later change on
evidence; it would join at the same seam by passing the release branch with the remote head, and it
would require amending the fast-forward scenario. It is not built here.

**Semantic owner and seam:** `src/ethos/adapters/repo/commit/integration.py`. A helper beside the
baseline resolution peels `refs/remotes/<remote>/<policy.release_branch>` — the field is declared at
`src/ethos/contracts/branch/roles.py:83` — when the update creates a ref under the proposal prefix.
`commit_range_admission_report` hands that commit to the range step (82-89), which passes it
through the existing `additional_baseline_commits` argument of `_introduced_commit_revisions`
(410-430, used today by the signature-repair path at 129). The function already documents its
result as "oldest-first objects outside the exact admitted baseline prefixes", so the exclusion adds
a third admitted baseline and changes no other parameter, return shape or ordering of that function.
Because the exclusion is resolved apart from the baseline, every baseline path of a new proposal ref
takes it: the declared remote's accepted ref (296-303) and a lane's accepted birth (330-334) alike;
`_baseline` itself is unchanged.

**Where the exclusion is visible:** the admission names it as `release_exclusion` in its report,
beside `baseline_commit` and `baseline_source`, and leaves it empty when nothing is excluded. A
refused probe's read-only continuation then narrows its own `git log` to
`baseline_commit..proposed ^release_exclusion`, so the commits that command lists are exactly the
ones admitted, and a reader can check the exclusion against the remote ref it names.

**Absent or unreadable release branch:** nothing is excluded and the whole range is enforced, which
is today's behaviour.

**Local-ref trust:** the exclusion reads the local remote-tracking ref, the same trust the baseline
already places in `refs/remotes/<remote>/<policy.accepted_branch>`. A ref behind the remote narrows
the exclusion: commits the remote published after the last fetch are still refused. A ref that
holds more than the remote now publishes widens it: if the remote's release branch was rewound or
rewritten after the last fetch, or the local ref was written by hand, the commits it still reaches
are excluded too. This Change adds no fetch or remote read to close that gap.

**Signer trust:** a commit that is not introduced receives no signature and no subject verdict,
matching the accepted rule that reuse asserts nothing about pre-adoption history (3930-3951). The
exclusion asserts reachability only; it does not vouch for those commits.

**Untouched:** the ancestry requirement on the baseline (324) and its two documented exceptions
(repaired peer-ref provenance, 325-329, and a lane's accepted birth, 330-334) still apply to the
baseline alone. The release branch is an exclusion, never a second baseline that the proposed
commit must descend from.

### D2. Every other commit stays enforced

**Rests on:** the exclusion is a property of reachability from the remote's release branch. A
commit that no ref of that remote holds — a lane's local commit, a candidate commit nothing
published yet — carries no such property.

**Considered:** excluding the whole range once it holds published commits; excluding by subject or
by author.

**Chosen because:** those would admit exactly the lane commits the policy exists to judge. The
spec keeps the falsifiers: a lane commit in the same range that breaks the policy still refuses the
ref, so does a commit reachable from no ref of the remote, and an absent release branch leaves the
range fully enforced.

### D3. The accepted body is rewritten inside the validator's limit

**Rests on:** OpenSpec's strict validation sets `MAX_REQUIREMENT_TEXT_LENGTH` to 500 and warns on a
MODIFIED requirement when the new body is longer than 500 **and** longer than the accepted body
(`dist/core/validation/validator.js` 680-688 read 2026-12-05); the extracted body trims each line,
drops blank lines and stops at the first `####` scenario header
(`dist/core/validation/requirement-text.js` 62-94), so scenarios cost nothing. The accepted body is
497 characters; the rewritten one is 496, measured with the same extraction.

**Considered:** an added requirement to carry the exemption (rejected in D1); scenario-only
language (rejected: a scenario that states an obligation the body does not carry is a parallel
truth, and the term would still be wide).

**Chosen because:** the definition cannot be appended to 497 characters, so the body is rewritten,
and the design states exactly what moved:

- Kept: "compile the commit policy", "subject grammar and SSH signature", "the tracked
  `[commit_policy]` declaration", "the repository-policy owner", "apply it only to introduced
  commits of a proposed ref update", "provider-neutral", "preserve the object format",
  "revalidate nothing outside that range", and the trusted baseline.
- Replaced: "newly introduced by one proposed Git ref update" by the two-clause definition;
  "commits already reachable from the trusted baseline" by "nothing outside that range", the same
  set once *introduced* is defined.
- Not carried: "optional", the path `.ethos/workspace.toml`, "existing", "the paradigm's",
  "Git", "reinterpret".

The last two are the only reductions in reach, and they are recorded rather than glossed. The
declaration is still named and still tracked, and the owner is still the repository-policy owner;
the path and its optionality live in `docs/` and in the workspace policy's own requirements.
`reinterpret` is not carried: the accepted sentence forbade reinterpreting or revalidating baseline
history, and the rewritten body states only revalidation. If a reviewer holds that reinterpretation
is a distinct risk that must stay in this body, another clause has to give way for it, because 500
characters cannot hold both; this Change chooses the obligation that has a caller.

## Risks / Trade-offs

- A shared admission moves for one adopter's shape. The exposure is bounded: only commits that the
  declared remote itself publishes on its release branch are excluded, and only for a new proposal
  ref; every other introduced commit stays enforced.
- The definition now depends on a second remote-tracking ref. An adopter whose release branch is not
  fetched gains nothing; the refusal it already has is unchanged.
- A forge that publishes to its release branch outside the release route is now absorbed by the
  exclusion. The spec leaves protecting that branch to the adopting owner; the neighbouring defect
  `forge-accepted-history-with-foreign-unsigned-commits` covers the accepted branch's own catch-up
  and stays open.
- A commit reachable only from another remote's branch — a peer that the repository does not
  declare — is not covered. The defect's "peer" is read here as the declared remote, the entity
  whose accepted ref the range already uses.

## Migration Plan

The Change lands as a release. The adopter binds it as a supply move; its
`release-line-reconciliation` task 3.3 reads the publication preview. The defect entry closes with
the release that carries this Change.

Ordering with `fast-forward-prestate-identity`: that Change's task 2.3 records the proposal entry
`open` when it creates the records, and this Change closes the same entry in task 2.2. If both land,
the later of the two must not reopen a closed entry; the entry is edited only when it is absent.
Whoever lands second adjusts its own task, not the other Change's text.

## Open Questions

None. Whether a forge should protect its release branch is a separate topic for adopters.
