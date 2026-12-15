# Tasks

## 1. Provider call

- [ ] 1.1 After 0.2.0 is tagged, split the bounded provider call in
      `adapters/mutation/publication/forge.py` into `provider_answer`, which returns parsed JSON or
      `None`, and `provider_rows` rebuilt on it. Done when
      `tests/unit/cli/land/publication/test_hosted_runs.py` and `test_retirement_reviews.py` pass
      unchanged and a new test reads a single-object answer.

## 2. Coordinates

- [ ] 2.1 Add the hidden group `forge` and its leaf `forge.target`
      (`contracts/operations/forge.py`, `application/forge.py`, `surface/cli/forge/__init__.py`, one
      `Group(name="forge")` in the catalog), answering provider, web URL, `owner/repo` path, API base
      and encoded project from `forge_web_repository`. Done when tests cover the local
      `forgeRepository` key, a credential-free https remote, an SSH-only remote left unresolved with the
      key named, and an undeclared or repeated `--peer` keeping `publication_peer_unknown` and
      `publication_peer_duplicate`.
- [ ] 2.2 Measure the JSON help catalog with the new hidden group. Done when the declared help
      payload budget test passes without a budget change.

## 3. Jobs

- [ ] 3.1 Add `adapters/mutation/publication/jobs.py` and the leaf `forge.job.show`, reading one
      GitLab job by id through `provider_answer`. Done when tests read a job's raw status word, commit
      and pipeline, a refused, late or malformed answer is unknown with `provider_query_failed`, no
      stderr and nothing written, and a GitHub peer is refused with
      `forge_job_action_unsupported:github`.
- [ ] 3.2 Add `forge.job.retry.probe` and `forge.job.retry.apply` with the codes
      `forge_job_head_mismatch`, `forge_job_retry_recorded`, `forge_job_not_retryable:<word>` and
      `forge_job_action_unsupported:github` in `contracts/codes/gaps.toml`. Done when tests show a
      retry admitted only for the raw words `failed` and `canceled` with a matching `--expect-head`,
      each refusal by its code in the order commit, recorded retry, status word, both retry modes
      refusing a GitHub peer, the probe writing nothing, the apply recording the request before and its
      outcome after, a second apply on one job id refused whatever the first outcome, and an unknown
      outcome naming a read of the job's pipeline.
- [ ] 3.3 Read the catalog's declaration rules and settle whether `forge.job.retry.apply` binds a
      receipt digest. Done when design.md - Decisions states the answer and the catalog declaration
      tests pass.
- [ ] 3.4 State the `forge` leaves under `[Unreleased]` in `CHANGELOG.md`. Done when the entry
      names the three leaves and the changelog check passes.

## 4. Integration

- [ ] 4.1 Run `ethos forge target . --peer github` and `--peer gitlab` on this repository and
      `ethos forge job show` on one finished GitLab guest job. Done when the coordinates equal those the
      session copy derives for the same clone and the job's status word and commit match the provider's
      page.

## Workflow follow-up

- Each consumer of the session copy moves to `ethos forge target` or the job leaves in its own lane
  after the implementation lands; the session copy is deleted when its last caller has moved.
- Archive the Change after its tasks are complete and its head is proven.
