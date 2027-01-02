# Proposal

## Why

A history rebuild can rewrite an accepted line and clear private addresses, but it cannot re-tag
the tags that line carried unless each one has a `release.promote` record: readiness yields
`rebuild_retag_unreleased` and admits only `retire`, so the only path left deletes the tag. Real
adopters carry such tags — openai-responses-proxy holds 84 tags mapped by completed repairs and 52
that point at five orphan root histories no repair covers, and none of the 52 has a release record.
`land --retag` cannot serve them either: it re-verifies 2,238 commits for every tag of a batch
(about 3.3 minutes a tag), and on a renamed repository every tag refuses with
`git_effect_repository_identity_mismatch` because the identity reader judges the original tag
object by today's profile.

## What Changes

- Rebuild readiness: a `retag` tag that has no release record is authorized by the rebuild record
  itself, which lands through its Change and whose apply records the exact old and new value. A
  `retag` tag whose release record names a maintenance base still admits only `retire`, and a tag
  message that names a private address still refuses. The `rebuild_retag_unreleased` gap retires.
- Publication: a tag that a verified rebuild re-created and whose original has no release record
  publishes on the rebuild's applied result and verified pairs, with `recreated_tag` set, and is
  not re-judged under today's CHANGELOG grammar.
- `land --retag`: one attestation read and one verification of each repair per batch, not per tag.
- `land --retag`: the original and re-created tag objects resolve through the historical identity
  reader and the asking checkout's head through today's profile; the plan is admitted when both tag
  objects carry one historical identity and the head the current one, and the receipt records both.
  Any other disagreement refuses with `git_effect_repository_identity_mismatch`.
- **BREAKING** for a record that relies on `rebuild_retag_unreleased`: such a `retag` ref now
  applies instead of refusing. No landed record is affected, since readiness refused it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: "Rebuild readiness proves discovered completeness before any effect"
  admits a `retag` without a release record; two added requirements state the record's
  authorization and the historical identity of a re-tag; the publication requirement "A
  re-created release tag publishes on its original qualification" admits a rebuilt tag that has
  no release record.

## Impact

- `src/ethos/adapters/repo/commit/rebuild/readiness.py`, `src/ethos/adapters/repo/release.py`,
  `src/ethos/adapters/repo/release_publication.py`,
  `src/ethos/adapters/mutation/accepted/retag.py`,
  `src/ethos/adapters/repo/git_effect_observation.py`,
  `src/ethos/adapters/repo/commit/repaired.py`, `src/ethos/contracts/codes/gaps.toml`.
- Tests: rebuild readiness, release publication, retag batches, repository identity.
- Out of scope: the rebuild of openai-responses-proxy itself, the actual re-tag of its 136 tags,
  and replacing a peer's original tag object, which the publication policy keeps unreplaced.
