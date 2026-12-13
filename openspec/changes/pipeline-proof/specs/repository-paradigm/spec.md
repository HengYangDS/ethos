## ADDED Requirements

### Requirement: A governed repository proves its CI with ETHOS

A governed repository SHALL run CI on at least one Forge, and on each Forge it runs CI on, a job
SHALL run ETHOS's full proof. The audit SHALL report each Forge without such a job, and a
repository with no pipeline file, as the reporting obligation `pipeline-proof`, without changing
the verdict; its repair SHALL name the common verification model `.config/ci/verification.cue`.

#### Scenario: The common verification model holds it

- **WHEN** a repository's GitHub and GitLab pipeline files are generated from
  `.config/ci/verification.cue`
- **THEN** no `pipeline-proof` gap is reported.

#### Scenario: A pipeline without the proof is reported

- **WHEN** a repository's GitHub workflow runs its tests and no ETHOS proof
- **THEN** the audit reports a `pipeline-proof` gap on `.github/workflows/`, and the verdict does
  not change.

#### Scenario: A repository with no CI is reported

- **WHEN** a repository tracks no pipeline file
- **THEN** the audit reports a `pipeline-proof` gap on `.config/ci/`.

### Requirement: Only a job's own full proof counts

A job SHALL count when its own commands run ETHOS's `prove` with `--execute` and `--full`, and
without `--gate` or `--readiness`: a GitHub `run` step, or a GitLab job's `script`, which the job
inherits through `extends` unless it writes its own. A GitLab key that starts with `.`, and
`default`, SHALL NOT count as a job, and `before_script` and `after_script` SHALL NOT count.

#### Scenario: A focused proof does not count

- **WHEN** the only ETHOS proof a GitLab job runs is
  `ethos prove --host --execute --full --gate <gate>`
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

#### Scenario: A template's script counts for the job that extends it

- **WHEN** a GitLab job without its own `script` extends a template whose `script` runs the full
  proof
- **THEN** no `pipeline-proof` gap is reported for GitLab.

#### Scenario: A template alone is no job

- **WHEN** the only GitLab key whose `script` runs the full proof starts with `.` and no job extends
  it
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

#### Scenario: A proof before the script does not count

- **WHEN** a GitLab job runs the full proof only in its `before_script`
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.
