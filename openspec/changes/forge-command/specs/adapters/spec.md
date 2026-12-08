## ADDED Requirements

### Requirement: A declared peer's forge coordinates and jobs are read by the product

The forge leaves SHALL resolve a declared peer's coordinates through the resolution that review
observation uses and SHALL read or retry one GitLab job by id through the provider's native client,
noninteractively and within a bound. A retry SHALL be admitted only when the provider reports the
job `failed` or `canceled` and its commit equals the expected head, SHALL record local evidence of
its request and outcome, and SHALL NOT be repeated when its outcome is unknown.

#### Scenario: Coordinates of a declared peer

- **WHEN** `ethos forge target` names a declared peer whose remote resolves to a web repository
- **THEN** it answers the provider, web URL, repository path, API base and encoded project
- **AND** a peer with only an SSH remote and no local key stays unresolved with the existing
  `forge_repository_unresolved:<name>` gap and its next action

#### Scenario: A retry of a job at another commit

- **WHEN** a retry names a job whose commit differs from `--expect-head`
- **THEN** it refuses with `forge_job_head_mismatch` and writes nothing

#### Scenario: A retry of a job that did not fail

- **WHEN** a retry names a job whose provider status word is not `failed` or `canceled`
- **THEN** it refuses with `forge_job_not_retryable:<word>` and writes nothing

#### Scenario: An authorized retry

- **WHEN** an admitted retry runs with `--apply --authorize`
- **THEN** it records the request before posting it and the outcome after
- **AND** it answers the new job as the job reader reads it

#### Scenario: A retry whose answer is lost

- **WHEN** the retry request is refused, late or answered with malformed data
- **THEN** the outcome is unknown, the record keeps it, and the next action reads the job's
  pipeline instead of retrying again

#### Scenario: A job action on a GitHub peer

- **WHEN** a job leaf names a GitHub peer
- **THEN** it refuses with `forge_job_action_unsupported:github`
