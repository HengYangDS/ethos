## ADDED Requirements

### Requirement: A bounded result keeps its native failure excerpt

When a result exceeds its payload budget, ETHOS SHALL keep inline, in the entry that carried it,
the identifying fields of any native process failure and the first 20 lines of its output, with a
count of omitted lines. The complete output SHALL remain in the digest-bound detail artifact.

#### Scenario: A blocked land reports why the native command failed

- **WHEN** a command's result exceeds its budget and an entry it reports carries a native
  process failure
- **THEN** the bounded entry keeps the failure's code, reason, command and first output lines
- **AND** it counts the omitted lines
- **AND** the digest-bound detail keeps the complete output

#### Scenario: A result within its budget is unchanged

- **WHEN** a result fits its budget
- **THEN** it carries the failure exactly as produced, without an excerpt
