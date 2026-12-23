## ADDED Requirements

### Requirement: A proof refused before its gates names the gates it did not run

When an executing proof with selected gates is refused before its first gate, its `data` SHALL hold
`executed` as false and SHALL list each selected gate under `not_run`. The human output of a result
whose `data` lists gates that did not run SHALL print them on one `not run:` line.

#### Scenario: The repository holds another gap

- **WHEN** `ethos prove --gate native-static --execute` meets a repository whose selected Change is
  incomplete
- **THEN** the result is refused for that gap and `data.not_run` holds `native-static`
- **AND** the human output prints `not run: native-static`

#### Scenario: The plan leaves an axis unproven

- **WHEN** the selected gates leave an axis of the code correctness map unproven
- **THEN** the refusal lists each selected gate under `data.not_run`

#### Scenario: A host proof is refused before its gates

- **WHEN** `ethos prove --host --execute --gate native-static` is refused for an axis that the
  selection leaves unproven
- **THEN** its `data.not_run` holds `native-static`

#### Scenario: The gates ran

- **WHEN** a focused proof runs its selected gates and one of them fails
- **THEN** its `data` lists no gate under `not_run`
