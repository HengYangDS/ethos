## ADDED Requirements

### Requirement: A bounded result keeps its native failure excerpt

When a result exceeds its payload budget, ETHOS SHALL keep inline, in each entry that carried
one, a native process failure's identifying fields and the first 20 lines of its output, with a
count of omitted lines. A failure the entry carries under `process_failure` SHALL be kept the
same way, and the entry's own scalar fields SHALL stay beside it. The complete output SHALL
remain in the digest-bound detail artifact.

#### Scenario: A blocked land reports why the native command failed

- **WHEN** a command's result exceeds its budget and an entry it reports carries a native
  process failure
- **THEN** the bounded entry keeps the failure's code, reason, command and first output lines
- **AND** it counts the omitted lines
- **AND** the digest-bound detail keeps the complete output

#### Scenario: A failure entry keeps its own fields

- **WHEN** the entry that carries a failure also names its own state or path
- **THEN** the bounded entry keeps those fields beside the excerpt

#### Scenario: A result within its budget is unchanged

- **WHEN** a result fits its budget
- **THEN** it carries the failure exactly as produced, without an excerpt

### Requirement: An excerpt stays bounded whatever the command wrote

Each kept field and line SHALL be capped in length, so one long line or cause cannot push the
failure's identity out of the result. The failure's output SHALL be stderr when the command
wrote more than whitespace to it, else stdout. When the result still does not fit, entries that
carry no failure SHALL move to the detail artifact before any excerpt does.

#### Scenario: An unbounded stream cannot displace the failure's identity

- **WHEN** the failure's output is longer than 20 lines or its lines are long
- **THEN** each kept field and line is capped
- **AND** the excerpt still fits the budget, counts the omitted lines and names the failure

#### Scenario: The budget gives up ordinary entries before an excerpt

- **WHEN** a bounded result still exceeds its budget after its entries were reduced
- **THEN** entries without a failure move first
- **AND** a failure's excerpt moves only once no ordinary entry remains
