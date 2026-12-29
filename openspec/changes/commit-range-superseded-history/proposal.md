# Proposal

## Why

After the 2026-12-28/29 signature repair rewrote the history of governed repositories, hosted
CI on the rewritten push fails in `hook commit-range` for two reasons that concern no new
commit. A fresh clone does not hold the old head object, so the step stops at
`commit_range_remote_unreadable:<before>`. When the clone does hold it, the non-ancestral range
has no local repair receipt and every rewritten commit is judged under the current commit
policy: openai-responses-proxy's run reports `commit_subject_invalid` on 372 old subjects.

## What Changes

- `commit_range_admission_report` (`src/ethos/adapters/repo/commit/integration.py`): in a
  non-ancestral range without a completed repair receipt, an introduced commit whose unsigned
  payload is conserved against a commit reachable from the remote head (tree, author,
  committer and message unchanged; parents correspond positionally, the relation
  `observe_history_repair_mapping` checks) is superseded: the commit policy's message and
  identity judgement is skipped, while the signature format and signer trust are still
  verified. A corrected commit and a new commit are judged as before. Tag targets follow the
  same rule.
- The hosted CI commit-range step (`.config/ci/pipeline.cue`, rendered into
  `.github/workflows/ci.yml` and `.gitlab-ci.yml`) fetches the remote-head object by its exact
  id when the checkout lacks it (`git fetch --no-tags origin <before>`); when the fetch fails
  the `commit_range_remote_unreadable` gap stays.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: the requirement "Commit policy applies to exact introduced commit
  ranges" states the superseded-commit rule for a non-ancestral range without a repair receipt
  and that an unreadable remote head stays a gap.

## Impact

- `src/ethos/adapters/repo/commit/integration.py` and its tests.
- `.config/ci/pipeline.cue` and its rendered workflows.
- Out of scope: the local repaired-history path (`repaired_peer_ref_provenance`), the
  `peer-identity` check, and any remote tag deletion or re-push.
