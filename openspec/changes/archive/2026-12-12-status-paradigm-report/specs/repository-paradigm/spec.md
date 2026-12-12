## ADDED Requirements

### Requirement: Status carries the paradigm report

`ethos status` SHALL evaluate the repository paradigm when the repository has a valid profile, and
SHALL carry that report's verdict, required gaps, reported gaps and next action in its payload. A
gap of a reporting obligation SHALL change neither the status verdict nor its next action.

#### Scenario: A required paradigm gap is visible in status

- **WHEN** `ethos status --json` runs in a governed repository whose paradigm report holds one
  required gap, such as an absent `.gitattributes`
- **THEN** the payload names that gap among its required gaps and its verdict is not a pass
- **AND** the payload's paradigm section holds the same verdict and next action as the repository
  audit's paradigm report

#### Scenario: A status blocked by the paradigm names its repair

- **WHEN** the only required gaps of a governed accepted root are the paradigm's, such as a
  `[branch_roles]` table left after closeout renamed its legacy refs
- **THEN** the status next action is the paradigm report's next action

#### Scenario: A reporting gap changes no status verdict

- **WHEN** the only paradigm gaps of a governed repository belong to an obligation the paradigm
  declares as reporting
- **THEN** the payload lists each of them among its reported gaps
- **AND** the status verdict and next action are what they are for the same repository with no
  paradigm gap

#### Scenario: A checkout without a valid profile is not evaluated

- **WHEN** `ethos status --json` runs in a directory with no `.ethos/profile.toml`, or with an
  invalid one
- **THEN** the payload carries no paradigm report
- **AND** the status verdict is decided by the gaps it reports today

### Requirement: The code ceiling decides from physical lines first

The per-file code ceiling SHALL compare a file's physical line count with the ceiling before it
measures effective lines, because a file at or below that count cannot hold more effective lines.

#### Scenario: A file below the ceiling is not measured

- **WHEN** a tracked Python file of 400 physical lines holds a token on every one of them
- **THEN** the ceiling reports no gap for it, and its source is not measured

#### Scenario: A file above the ceiling is measured

- **WHEN** a tracked Python file holds 501 effective lines among more than 501 physical lines
- **THEN** the ceiling reports that file with the 500-line ceiling

#### Scenario: An unreadable source is reported at any size

- **WHEN** a tracked Python file of 20 physical lines does not parse
- **THEN** the ceiling reports `repository_paradigm_code_size` for it

#### Scenario: A lexer language keeps its measure

- **WHEN** a tracked Go file of 501 effective lines among 560 physical lines is measured
- **THEN** the ceiling reports it, because its effective lines exceed 500
