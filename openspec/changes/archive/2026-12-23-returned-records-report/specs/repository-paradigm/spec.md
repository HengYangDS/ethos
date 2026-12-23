## MODIFIED Requirements

### Requirement: The decisions directory follows the decision-record form

The paradigm report SHALL report, as the reporting obligation `decision-record-form`, each deviation
of a repository's decisions directory from the Docs Registry's form that its front matter and file
name do not already show, a removed record that is due to return included. Each gap SHALL name its
record or path with a repair, and SHALL change no verdict.

#### Scenario: A record's role is not decision

- **WHEN** a record-named page in the decisions directory does not declare `role: decision`
- **THEN** the report names it under `decision-record-form` with a repair that writes the role and,
  where they are absent, the `decision_id` of its number and `decision_status`

#### Scenario: A record lacks its date or writes it in the body

- **WHEN** a record has no `date`, a `date` that is not a `YYYY-MM-DD` day, or a body line that
  begins with `Status:` or `Date:`
- **THEN** the report names the record under `decision-record-form` with the edit that moves the
  value into the front matter or writes the day

#### Scenario: A body line in a code block is an example

- **WHEN** a record's body holds a `Status:` or `Date:` line inside a fenced or indented code block
- **THEN** no `decision-record-form` gap names it
- **AND** a page with a departing state whose body holds a `Status:` line inside such a block keeps
  the example as written under the departing-state repair

#### Scenario: The directory holds something other than its records and README

- **WHEN** the decisions directory holds a second index page, a template or a subdirectory
- **THEN** the report names each path with a repair: a record-named file below the directory moves
  to it, a direct child that is not a record is removed or renamed to a record's name, and any
  other path below the directory is removed

#### Scenario: A number has no index row

- **WHEN** a number from 1 to the highest record number has no row whose first cell begins with
  `DR-NNNN` in the README's table
- **THEN** the report names the README and that number with a repair that adds the row and, for a
  number without a file, says why
- **AND** a number named only in a later cell of another row does not count as its row

#### Scenario: A removed record's row says that it returns

- **WHEN** the README's table has a row for a number without a record file, and the row says that
  the record returns with the engine that reads its status
- **THEN** the report names the README and that number with a repair that returns the record with
  the form's front matter, `restored_from` and its banner

#### Scenario: A row owes no record

- **WHEN** a row says only why its number has no record, or a record file under any name holds the
  number
- **THEN** the report asks for no return of that number

#### Scenario: A conforming directory

- **WHEN** every record has its date in its front matter, no body status or date line, the directory
  holds only records and its README, the README has a row for every number, and no row of a number
  without a file says that its record returns
- **THEN** no `decision-record-form` gap is reported
