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

A job SHALL count when one of its steps runs ETHOS's `prove` with `--execute` and `--full` and no
other argument than `--host` or `--json`; a redirection and its target are no argument. A GitHub
`run` step and a line of the `script` a GitLab job runs, its own or the one it inherits, are its
steps; `before_script` and `after_script` SHALL NOT count.

#### Scenario: A focused proof does not count

- **WHEN** the only ETHOS proof a GitLab job runs is
  `ethos prove --host --execute --full --gate <gate>`
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

#### Scenario: Another argument does not count

- **WHEN** the only ETHOS proof a GitLab job runs is
  `ethos prove --host --execute --full --scope docs`, or the same with `--full=false`
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

#### Scenario: A proof before the script does not count

- **WHEN** a GitLab job runs the full proof only in its `before_script`
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

### Requirement: A proof step counts only when written in plain words

A step SHALL count as a proof only when it is one line of plain words (ASCII letters, digits and
`_./=-`) and redirections to plain targets; a Forge expression that closes on its line SHALL read
as part of a word and SHALL NOT make a word or target alone, a line continuation SHALL join its
lines, and a comment MAY end the step. A step with any other shell
syntax, such as a quote, an escape, an expansion or an operator, SHALL NOT count.

#### Scenario: The model's proof step counts

- **WHEN** a GitLab job runs `mise exec --locked -- ethos prove --host --execute --full --json`,
  its report redirected by `> build/evidence/ci/verification.json`
- **THEN** no `pipeline-proof` gap is reported for GitLab.

#### Scenario: Shell syntax does not count

- **WHEN** the only ETHOS proof a GitLab job runs is
  `ethos prove --host --execute --full > "report.json"`, which quotes its target
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

### Requirement: A GitLab job runs the script it inherits

A GitLab job without its own `script` SHALL run the `script` of the last parent it extends that
declares one, and a parent that the pipeline file does not hold SHALL end that search with no
`script` read. A key that starts with `.`, and a key that configures the whole pipeline
(`after_script`, `before_script`, `cache`, `default`, `image`, `include`, `services`, `stages`,
`variables`, `workflow`), SHALL NOT count as a job.

#### Scenario: A template's script counts for the job that extends it

- **WHEN** a GitLab job without its own `script` extends a template whose `script` runs the full
  proof
- **THEN** no `pipeline-proof` gap is reported for GitLab.

#### Scenario: A parent outside the file stands in for no other

- **WHEN** a GitLab job extends a template whose `script` runs the full proof and, after it, a
  template that the pipeline file does not hold
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.

#### Scenario: A template alone is no job

- **WHEN** the only GitLab key whose `script` runs the full proof starts with `.` and no job extends
  it
- **THEN** the audit reports a `pipeline-proof` gap on `.gitlab-ci.yml`.
