# Proposal

## Why

Sessions derive a repository's forge coordinates themselves: in one session's tool kit 17 tools
call one copy of the derivation, 6 more reach it through a wrapper, and 6 derive it privately (read
2026-12-06). A copy that drifted from the product's own resolver cost a governed repository's API
reads a 404 until it was patched (2026-12-03). The owner decided on 2026-12-03 that this derivation
moves into the product.

## What Changes

- A new hidden catalog group `forge` with three leaves, each naming a declared peer:
  `ethos forge target <root> --peer <id>` (read: the peer's web URL, `owner/repo` path, API base
  and encoded project), `ethos forge job show … --job <n>` (read), and
  `ethos forge job retry … --job <n> --expect-head <sha>`, a probe that writes nothing and, with
  `--apply --authorize`, a retry (`local-evidence-write remote-write`, `authorize`) read back by the
  same reader.
- Retry is admitted only when the provider's own status word is `failed` or `canceled` and the
  job's commit equals `--expect-head`; the apply records local evidence of the request and its
  outcome, and an unanswered request is an unknown outcome, never retried again. New gap codes
  `forge_job_head_mismatch`, `forge_job_not_retryable:<word>` and
  `forge_job_action_unsupported:github`; an undeclared or repeated `--peer` keeps the existing
  `publication_peer_unknown` and `publication_peer_duplicate`.
- Coordinates come from the existing resolver unchanged, so review observation and the new leaves
  share one derivation: an SSH-only remote stays unresolved and names the local `forgeRepository`
  key.
- The bounded provider call is split so that one answered object can be read; the existing reader
  of a list keeps its behaviour on top of it.

Not breaking: no existing command's behaviour, output or gap code changes. The JSON help catalog
grows by one hidden group inside its declared budget.

Out of scope: cancelling a job; a commit's pipelines and jobs, which `publish --observe-hosted`
owns; moving any consumer onto the new leaves, which each consumer does after this lands; setting
the local key in any other repository.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: "Group commands are catalog operations" names `forge` among its groups, so the
  new leaves are bound by it.
- `adapters`: an added requirement: a declared peer's coordinates read by the review-observation
  resolution, and one forge job read and retried by id, noninteractive and bounded, a retry refused
  without a matching head and recorded locally.

## Impact

- Product: new `contracts/operations/forge.py`, `application/forge.py`, `surface/cli/forge/` and
  `adapters/mutation/publication/jobs.py`; changed `contracts/operations/catalog.py` (one group),
  `adapters/mutation/publication/forge.py` (the split) and `contracts/codes/gaps.toml` (three
  codes).
- Schedule: the Change is filed now and its implementation lands after 0.2.0, because the split
  touches `publish --observe-hosted`, which the release reads. Until then the session copy of the
  derivation stays in use.
- Consumers: each tool that derives coordinates moves to `ethos forge target` one at a time after
  the implementation lands. A clone whose declared peer has only an SSH remote needs one local
  `forgeRepository` key, set by the session that owns that clone.
