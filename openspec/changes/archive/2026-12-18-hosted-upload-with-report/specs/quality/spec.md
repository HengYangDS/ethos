## ADDED Requirements

### Requirement: A hosted verification uploads only a report it wrote

The common CI model's generated GitHub verification job SHALL run its artifact upload step only
when the job is not cancelled and the report file exists. A job whose earlier step failed, or that
was cancelled before the report exists, SHALL NOT add an upload failure; a run that wrote its
report SHALL still upload it with the declared retention and paths.

#### Scenario: An earlier step fails before the report exists

- **WHEN** a step of a generated GitHub verification job fails before the report file is written
- **THEN** the generated upload step is skipped
- **AND** the job reports the earlier step's failure only

#### Scenario: The job is cancelled before the report exists

- **WHEN** the generated GitHub verification job is cancelled before the report file is written
- **THEN** the generated upload step is skipped

#### Scenario: The verification step wrote its report

- **WHEN** the verification step writes the report file, whether it passes or fails
- **THEN** the generated upload step runs with the report and evidence paths and
  `retention-days: 14`
- **AND** its missing-file setting remains `error`
