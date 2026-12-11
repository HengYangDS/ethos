## ADDED Requirements

### Requirement: A proof result carries why an executed gate did not pass

A proof result SHALL carry, for each gate it executed whose verdict is not `pass`, a bounded
excerpt of the output that names its cause, under that gate's `data.checks` entry as
`failure_output`: the first lines of the stream the command wrote, stderr when it wrote any, else
stdout, each line and the whole excerpt capped, with the stream's name and the count of lines left
out. A gate whose verdict is `pass` SHALL carry none. The gap name `gate_failed:<gate>` SHALL keep
its present form.

#### Scenario: A gate's cause is only on its stderr

- **WHEN** an executed gate ends `block` and the words that name its cause appear only on its stderr
- **THEN** the result's `data.checks` entry for that gate carries them under `failure_output`
- **AND** the result stays within its inline budget without a detail artifact

#### Scenario: A passing gate carries no output

- **WHEN** an executed gate ends `pass`, or a proof runs no gate
- **THEN** its `data.checks` entry carries no `failure_output`
- **AND** the result is no larger for it than before this requirement

#### Scenario: A result over its budget keeps the same excerpt

- **WHEN** a proof result exceeds its payload budget and reports failing checks
- **THEN** each `bound` failing entry keeps the lines its check recorded
- **AND** the excerpt is not counted twice toward the budget

#### Scenario: A refused proof carries the same excerpt it recorded

- **WHEN** a proof's gates ran and the proof then refuses for a quality obligation or a source
  change
- **THEN** the refusal's `data.checks` carries each failed gate's excerpt
- **AND** the artifact keeps both streams whole
