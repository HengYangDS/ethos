## ADDED Requirements

### Requirement: A result names the registered repair of each gap

For each distinct code among a result's required gaps whose registry row states a repair, ETHOS
SHALL add one note with that code and that repair to the result's `diagnostics`, and the human
output SHALL print it. A repair equal to the result's next action SHALL NOT be repeated. The notes
SHALL change no verdict, gap, next action or exit status.

#### Scenario: A refused command lists a code with a repair

- **WHEN** a command's result lists `openspec_active_change_ambiguous` with the names of two Changes
- **THEN** its JSON `diagnostics` hold one note of kind `repair` with that code and its registered
  text
- **AND** the human output prints the text on a `repair:` line before the next action

#### Scenario: One code is listed for many subjects

- **WHEN** a result lists the same code for several files
- **THEN** it holds one repair note for that code

#### Scenario: No listed code has a repair

- **WHEN** no required gap of a result has a registered repair
- **THEN** the result is the one that the command returned
