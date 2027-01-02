# Spec Delta

## MODIFIED Requirements

### Requirement: Product layout remains repository-owned

The paradigm SHALL NOT prescribe product or domain structure. Source trees, content, media, test
organization, documentation subject layout and provider shape SHALL remain the repository's
choice, provided they do not occupy a carrier that the paradigm owns and every directory stays
within the declared directory fan-out bound.

#### Scenario: Different product shapes conform

- **WHEN** one repository keeps `cmd/` and `internal/` and another keeps `content/` and `media/`
- **THEN** neither receives a paradigm gap for those trees

## ADDED Requirements

### Requirement: The paradigm bounds a directory's direct files

The paradigm SHALL declare a ceiling on the authored tracked files a directory holds directly,
and SHALL report every directory whose direct files exceed it with its count, the ceiling and a
repair that asks for a split by capability into subdirectories.

#### Scenario: A flat directory

- **WHEN** an authored directory holds more tracked files directly than the ceiling
- **THEN** the report names the directory, its count, the ceiling and the split repair

#### Scenario: A directory at the ceiling

- **WHEN** an authored directory holds exactly the ceiling's files directly
- **THEN** the report names no gap for it

#### Scenario: The gap reports before it refuses

- **WHEN** a directory is over the ceiling and the obligation is declared a reporting obligation
- **THEN** the status and proof results pass and name the gap under the reported gaps with its repair
- **AND** when the obligation is no longer a reporting one, the same gap is required and blocks the verdict

### Requirement: The directory ceiling is a parameter with exemptions

Files under received paths, under an effective record root and under a retained root SHALL NOT be
counted toward the ceiling. The ceiling SHALL be a declared parameter, defaulting to 50 files
within a bound of 200, which a repository binding may lower, or raise with its reason, in
`.ethos/rules.toml` `[paradigm.structure]`.

#### Scenario: Received files are not counted

- **WHEN** a directory holds files that Git attributes mark vendored or generated
- **THEN** those files are not counted toward the ceiling

#### Scenario: A record root is not counted

- **WHEN** a directory is under an effective record root or a retained root
- **THEN** its files are not counted toward the ceiling

#### Scenario: A repository tightens the ceiling

- **WHEN** a repository declares a lower value in `[paradigm.structure]`
- **THEN** the lower value is the ceiling for that repository

#### Scenario: A repository raises the ceiling with its reason

- **WHEN** a repository declares a higher value within the bound with its reason
- **THEN** the higher value is the ceiling, and without its reason the declaration is reported and the default stays in force
