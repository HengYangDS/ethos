## ADDED Requirements

### Requirement: A record due to return is named

The paradigm report SHALL name, under the reporting obligation `decision-record-form`, each number
that has no record file and whose row in the README's table says its record returns with the engine
that reads its status. The repair SHALL ask for the record's return with the form's front matter,
`restored_from` and its banner. The gap SHALL change no verdict.

#### Scenario: A removed record's row says that it returns

- **WHEN** the README's table has a row for a number without a record file, and the row says that
  the record returns with the engine that reads its status
- **THEN** the report names the README and that number under `decision-record-form` with a repair
  that returns the record

#### Scenario: A row says why a number has no record

- **WHEN** the README's table has a row for a number without a record file, and the row says only
  why no record was written
- **THEN** no `decision-record-form` gap names that number

#### Scenario: The record has returned

- **WHEN** a record file holds the number and its row links the file
- **THEN** no `decision-record-form` gap names that number
