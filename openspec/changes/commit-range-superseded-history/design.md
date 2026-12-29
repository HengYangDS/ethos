# Design

## Context

`commit_range_admission_report` (`src/ethos/adapters/repo/commit/integration.py`) resolves a
baseline in `_baseline` and judges the introduced revisions in `_admitted_range`.

- `_baseline` peels the remote head (`remote_head`) and asks `is_ancestor(baseline,
proposed_commit)`. For a non-ancestral range it asks `repaired_peer_ref_provenance` for a
  completed repair receipt in this checkout's attestation set. A fresh CI clone has none, so
  `repair` is `None` and the range continues.
- `_admitted_range` takes `revisions = rev-list proposed --not baseline ...` (for a rewritten
  history every rewritten commit, because the old objects are not ancestors), then
  `_validate_commit_revisions` runs `evaluate_commit_policy` for every revision: message
  (`commit_message_gaps`: subject grammar and private address), identity gaps and the signature
  policy; it then runs `verify_commit_trust` for the revisions whose signature policy passed.
- When the remote head object is missing, `peel_commit` is empty and `_baseline` returns
  `commit_range_remote_unreadable:<remote_head>`.

The rewrite (`history.py::prepare_history_repair`) changes only the signature header and the
parent lines of each commit; tree, author, committer and message are untouched unless a
correction names them. `observe_history_repair_mapping` proves that conservation pairwise with
`replacement_payload(..., correction=None)`.

## Goals / Non-Goals

Goals: a non-ancestral range without a repair receipt admits rewritten commits whose payload
is conserved, while still verifying their signature; a corrected or new commit is judged as
before; an unreadable remote head stays a gap; hosted CI fetches the exact remote-head id.

Non-Goals: no relaxing of the subject grammar or identity policy; no change to the
repaired-history path with a local receipt; no change to the `peer-identity` check; no change
to the published `remote_head` value.

## Decisions

**D1. Payload identity over the DAG.** A commit's identity is a SHA-256 digest over its
unsigned payload (signature headers removed) with every `parent <oid>` line replaced by the
parent's identity. Two commits are payload-equal exactly when the identities are equal, which
is the relation `observe_history_repair_mapping` checks with `replacement_payload(...,
correction=None)`: same tree, author, committer and message, and parents that correspond
positionally. Identities are computed oldest-first over the union of the remote-head reachable
history (`rev-list baseline`) and the introduced revisions; every parent is in that union or
is an ancestor of the baseline.

**D2. A payload-equal introduced commit is superseded for judgement only.** In
`_validate_commit_revisions`, a superseded revision keeps the signature policy gaps and the
trust verification (`verify_commit_trust` and its object gaps) and drops the message and
identity gaps. A correction changes author, committer or message, so its identity differs and
it is judged under the commit policy; a new commit has no old identity and is judged the same.
`record_marker_gaps` still covers every revision.

**D3. Only without a repair receipt and only when non-ancestral.** `_baseline` already
computes `ancestral`; it returns it to `_admitted_range` (or `_admitted_range` recomputes
`is_ancestor`), and the identity set is computed only when `repair is None` and `ancestral` is
false. A repaired-history range keeps its existing path.

**D4. Tag targets share the path.** `_admitted_range` is the single owner for branch and tag
ranges; a tag update whose peeled remote head is not an ancestor of the tag target gets the
same rule with no separate code.

**D5. Hosted CI fetches the exact remote-head id.** The push step of `.config/ci/pipeline.cue`
(rendered to `.github/workflows/ci.yml` and `.gitlab-ci.yml`) runs `git cat-file -e
<remote-head>^{commit}` and, when that fails, `git fetch --no-tags origin <remote-head>` before
`ethos hook commit-range`. Admission stays read-only; a fetch that fails leaves the gap.

## Risks / Trade-offs

- [Cost of reading both histories] -> the union is one `rev-list` plus one `read_objects`
  batch; for a full rewrite of a large repository it reads every commit object once.
- [A new commit whose payload equals an old commit] -> it is the same content under a new
  parent; treating it as superseded skips only message and identity judgement, and its
  signature is still verified.

## Migration Plan

One lane; a revert restores the previous admission.
