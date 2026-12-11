## ADDED Requirements

### Requirement: A proof result carries why an executed gate did not pass

A proof result SHALL carry, for each gate it executed whose verdict is not `pass`, a bounded
excerpt of what its command wrote, under that gate's `data.checks` entry as `failure_output`:
its stderr's lines before its stdout's, each line and the whole excerpt capped, with the streams
it drew on and the count of lines left out. A gate that passed, or did not run, SHALL carry
none. The gap name `gate_failed:<gate>` SHALL keep its present form.

#### Scenario: A gate's cause is only on its stderr

- **WHEN** an executed gate ends `block` and the words that name its cause appear only on its stderr
- **THEN** the result's `data.checks` entry for that gate carries them under `failure_output`
- **AND** the excerpt stays inline even when the result also writes its detail artifact

#### Scenario: A warning on stderr does not hide a cause on stdout

- **WHEN** an executed gate ends `block` with a warning on its stderr and the words that name its
  cause on its stdout
- **THEN** the excerpt carries both, so the cause is visible

#### Scenario: A passing gate carries no output

- **WHEN** an executed gate ends `pass`, or a proof runs no gate
- **THEN** its `data.checks` entry carries no `failure_output`
- **AND** the result is no larger for it than before this requirement

#### Scenario: A result over its budget keeps the same excerpt

- **WHEN** a proof result exceeds its payload budget and reports failing checks
- **THEN** each `bound` failing entry keeps the lines its check recorded, without reading the
  streams again

#### Scenario: A refused proof carries the same excerpt it recorded

- **WHEN** a proof's gates ran and the proof then refuses for a quality obligation or a source
  change
- **THEN** the refusal's `data.checks` carries each failed gate's excerpt
- **AND** the artifact keeps both streams whole
