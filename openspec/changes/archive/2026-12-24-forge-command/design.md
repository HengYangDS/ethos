# Design

## Context

The product already resolves a declared peer's web repository for review observation:
`forge_web_repository(root, remote)` in `src/ethos/adapters/mutation/publication/forge.py` reads the
local `remote.<name>.forgeRepository` key, else a credential-free http(s) remote, and leaves an SSH
or scp-like remote unresolved, with a next action that sets that local key; the requirement "Forge
review observation uses declared API coordinates" in `adapters` holds that rule. `provider_rows` in
the same module makes one bounded, noninteractive provider call and returns a list of objects or
`None`, so a single-object answer (one job, a retry's new job) cannot be read today.
`hosted_runs.py` reads a commit's runs and keeps no job id. Every `remote-write` operation today is
in `contracts/operations/publish.py`, and each also writes local evidence. Group leaves refuse
`--authorize` outside their selected mode (`command-plane`, "Group commands are catalog
operations"). See proposal.md - Why for the drift this answers.

## Goals / Non-Goals

**Goals:**

- One derivation of a declared peer's coordinates, the one review observation already uses.
- One job read and one job retried by id, bounded, noninteractive, and recorded when it writes.
- No existing command, output or gap code changes.

**Non-Goals:**

- Mapping an SSH host to a web URL. The resolver would then breach the review-observation rule, or a
  second resolver would give one fact two derivations; the product's local key already covers the
  case.
- Listing a commit's pipelines or jobs, which `publish --observe-hosted` owns.
- Cancelling a job; no consumer cancels one.

## Decisions

- **A hidden group `forge` with three leaves.** Maintainer mechanics stay hidden, as `host` does;
  each leaf names a declared peer selected by `select_publication_peers`, so an undeclared or
  repeated peer keeps the existing codes, and a repository that declares no such peer is refused.

  | operation               | command                                                 | effects                                              | authorization |
  | ----------------------- | ------------------------------------------------------- | ---------------------------------------------------- | ------------- |
  | `forge.target`          | `ethos forge target <root> --peer <id>`                 | `read`                                               | none          |
  | `forge.job.show`        | `ethos forge job show <root> --peer <id> --job <n>`     | `read remote-read`                                   | none          |
  | `forge.job.retry.probe` | `ethos forge job retry … --job <n> --expect-head <sha>` | `read remote-read`                                   | none          |
  | `forge.job.retry.apply` | the same with `--apply --authorize`                     | `read remote-read local-evidence-write remote-write` | `authorize`   |

  `target` answers the provider, web URL, `owner/repo` path, API base (`scheme://netloc`) and the
  URL-encoded project in JSON; callers read fields from it, and no shell `eval` output is built.
  Alternative: one leaf per coordinate, as the session copy has; rejected, because one answer keeps
  them consistent.

- **Retry is admitted by the raw provider word and the head.** Only `failed` or `canceled`, read
  raw rather than through the word-to-state table (which maps `canceling`, `timed_out` and `stale`
  to `failed`), and only when the job's commit equals `--expect-head`. The checks run in this order
  and the first that fails answers: the commit (`forge_job_head_mismatch`), a retry already
  recorded for the job id (`forge_job_retry_recorded`), then the status word
  (`forge_job_not_retryable:<word>`); a refusal writes nothing. A job allowed to fail is admitted
  the same way. A job id alone pins neither commit nor pipeline, so the head is what makes a stale
  retry visible.
- **Probe and apply, recorded locally.** The group rule refuses `--authorize` outside its mode, so
  the retry has a mode that writes nothing and one that writes. Apply records local evidence of the
  request (peer, job, head) before the request and of its outcome after, on the carrier that
  `publish.apply` uses. A refused, late or malformed answer to the request is an unknown outcome: it
  may have run, so the record keeps the unknown outcome and the next action is a read of the job's
  pipeline, never a second retry. A job id is posted at most once: apply refuses an id whose record
  already holds a request, whatever its outcome, and a retried job that fails again is retried by
  its new id. Apply binds no receipt digest: the catalog's rules ask a write for an authorization
  kind and a verdict exit and for no receipt, and the request is whole in its arguments. The record
  is an Attestation of the predicate `forge:job-retry`, kept until it is released by hand, and one
  local lock holds the reading of the records and the writing of the request together.
- **GitLab only for jobs.** On a GitHub peer both job leaves answer
  `forge_job_action_unsupported:github`; the one live retry is a GitLab guest job.
- **The provider call is split.** `provider_answer` makes the bounded call and returns parsed JSON
  or `None`; `provider_rows` is rebuilt on it with its behaviour unchanged. A new
  `adapters/mutation/publication/jobs.py` beside `hosted_runs.py` reads one job and posts its retry
  (`glab api -X POST projects/<p>/jobs/<n>/retry`), reusing that module's word-to-state table for
  display.
- **The root is the option that every command has.** The table writes `<root>` for `--root`.
- **Where each part lives.** Kernel half `contracts/operations/forge.py`, application half
  `application/forge.py`, which joins the control fence as the body of a group command that writes,
  two groups in the catalog, `forge` (hidden) and `forge job`, four codes in
  `contracts/codes/gaps.toml` beside `provider_query_failed`, now registered as a gap, and one
  `[Unreleased]` entry in `CHANGELOG.md`. The reads write
  nothing to disk and no leaf reads a token; a read answer that is refused, late or malformed is
  unknown with the existing `provider_query_failed` reason and no stderr.

## Risks / Trade-offs

- [The split changes the call that `publish --observe-hosted` and retirement review use] → Their
  tests (`tests/unit/cli/land/publication/test_hosted_runs.py`, `test_retirement_reviews.py`) pass
  unchanged in the lane; the implementation lands after 0.2.0, so the release does not carry it.
- [The help catalog grows] → One hidden group, measured against the declared help payload budget
  in the lane.
- [A retry posted twice] → Apply refuses a job id whose record already holds a request, so the
  product posts one id at most once; a second clone holds its own record and is not covered.
- [Consumers whose peer has only an SSH remote] → They need one local key, set by the session that
  owns each clone; the product names the command.

## Migration Plan

The implementation lands after 0.2.0. Then each consumer of a session copy moves to `ethos forge
target` or the job leaves one at a time, in its own lane; the session copy is deleted when its last
caller has moved. Rollback is the revert of the implementation commit: no stored state depends on
the leaves.
