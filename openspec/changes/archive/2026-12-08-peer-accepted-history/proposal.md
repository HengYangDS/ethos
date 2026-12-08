# Proposal

## Why

A Work Lane cannot take, through the product, the accepted history of a declared publication peer
that holds a commit without a trusted signature, such as the merge commit a Forge creates for a
merge request. `ethos lane refresh-base --strategy merge --source-ref` takes a Work Lane ref alone,
and the merge continuation judges every commit that the second parent brings, the peer's own
accepted history included. The publication admission, the push hook and the commit-range gate of a
proof count from the peer's branch and do not judge that history again; the merge is the one
judgement of the four that does. The open known defect
`forge-accepted-history-with-foreign-unsigned-commits` records the state, and one governed
repository met it on 2026-11-30.

The repository paradigm asks for a trusted signature "on every introduced commit" and does not say
whether a commit that a peer's accepted branch already holds is introduced by the Lane that merges
it. The owner ruled on 2026-11-30 that it is not (DR-0041).

## What Changes

- The merge command takes, as its explicit source, the tracking ref of the accepted branch of a
  declared publication peer, when the publication declaration that the Lane's head holds before
  the merge reads and has no gap in that commit and the checkout configures that peer's Git
  remote. Every other tracking ref stays refused.
- The merge continuation does not count as introduced a commit that such a branch already holds,
  whichever source brings it. Every other commit is judged as before. The peers are those that the
  Lane's own head declares, and the declaration and the file that it names are judged in that
  commit, so history that a merge brings can neither declare the peer that would exempt it nor
  clear a gap of that declaration.
- The commit-range gate of a proof and the merge now ask one function which declared peers the
  checkout configures.
- Requirement texts: one scenario of "Merge continuation binds exact native state" changes in one
  sentence, and one requirement with five scenarios is added, all in `repository-transaction`.
- DR-0041 records the ruling. The reference page's paragraph on `--source-ref` names the second
  kind of source, and the known defect entry closes.

Not breaking: the merge admits one kind of source and one kind of commit that it refuses today, and
refuses nothing that it admits today.

Out of scope: a plain `git merge` in a Lane, which judges no signature (recorded as a known defect
of its own); the catch-up of a local accepted branch to a peer's; the signature repair of the
governed repositories; any replacement of a Forge's history.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-transaction`: one requirement added, one modified in one scenario.

## Impact

- Code: `src/ethos/adapters/repo/commit/integration.py` (the accepted history of the configured
  peers and its passing into the range judgement), `src/ethos/adapters/repo/merge/effect.py` (the
  continuation names that history), `src/ethos/adapters/mutation/lane_lifecycle/merge.py` (the
  source rule), `src/ethos/adapters/gates/commit_ranges.py` (the shared reader of configured peers),
  `src/ethos/repository/release/publication.py` (the topology takes the judge of a path that the
  declaration names) and `src/ethos/adapters/repo/git.py` (that judge for a commit's tree).
- Tests: one new module under `tests/unit/lanes/lifecycle/`.
- Documents: DR-0041 and its index line, `docs/reference/integration-and-release.md`, the known
  defect entry, the changelog.
- Governed repositories: none must change. A repository that merges the unsigned accepted history
  of one peer is refused at the judgement for a branch that lacks it, another peer's accepted
  branch or a release branch, as it is today for any commit that such a branch lacks.
