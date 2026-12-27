# Design

## Context

See the [proposal](proposal.md). Read at the lane base `3afe843cb`:

- `publication_source_baseline` (`src/ethos/adapters/repo/release_publication.py:77-84`) calls
  `accepted_release_source(repo, proof_head, ref=target_ref, old=remote_head, new=source_oid)` and
  then, for every `refs/tags/` target, `release_tag_policy(repo, proof_head, tag)`.
- `accepted_release_source` (`src/ethos/adapters/repo/release.py:169`) reads the tag's provenance:
  `release_provenance` for a tag with its own release record, else `mapped_release_provenance`
  (`release.py:417`) for a re-created tag bound by one `release:mapped-retag` receipt or by an
  applied rebuild's pairs. It returns `qualification` from the original record's embedded proof.
- `release_tag_policy` (`release.py:156`) checks the declared tag, the version at `proof_head`,
  and `changelog_errors` of the CHANGELOG at `proof_head` under today's paradigm.
- `immutable_tag_commit` already checks the tag object and its header name for every tag target
  before this point.

## Goals / Non-Goals

Goals:

- A re-created tag bound by a receipt or an applied rebuild publishes on its original record's
  proof, whatever today's CHANGELOG grammar says about the tag commit.
- A tag that neither binds, and every new tag, keeps today's `release_tag_policy`.

Non-Goals:

- Changing `release_tag_policy`, the readiness rule, the CLI or the `history-rebuild-publish`
  requirement text.
- Re-judging or rewriting historical CHANGELOG files.

## Decisions

**D1. The provenance owner states that the tag was re-created.** `accepted_release_source`
already chooses between `release_provenance` and `mapped_release_provenance`; it returns
`recreated_tag: true` only when the mapped branch supplied the plan. Publication does not
re-derive the mapping, so the decision has one reader and one source.

**D2. Skip today's policy only for a re-created tag.** `publication_source_baseline` calls
`release_tag_policy` when the tag is not marked `recreated_tag`. For a bound re-created tag the
original release record's qualification is the qualification; a tag with no binding keeps the
current policy, as the requirement's second scenario states. The tag object's own signature,
header name and immutable identity are still checked by `immutable_tag_commit`, and an undeclared
tag is refused earlier by `publication_ref_admission`. The declared-tag and version checks of
`release_tag_policy` belong to today's policy as well: the original record was created under the
policy of the original commit, which the receipt or rebuild pairs verify.

## Risks / Trade-offs

- A re-created tag whose original record no longer verifies does not reach the skip:
  `mapped_release_provenance` refuses or returns nothing, and the tag falls back to today's
  policy. No new trust is granted to an unverified mapping.

## Migration Plan

One lane: the two-line change, the regression test, a full precheck and proof, then the normal
landing and a release, since 数据部门工作守则 continues its rebuild on the released runtime. Rollback
is the revert of the commit.

## Open Questions

None.
