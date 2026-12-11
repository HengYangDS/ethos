## ADDED Requirements

### Requirement: The paradigm declares the documentation role homes and required documents

The paradigm's `[documents]` table SHALL declare the seven first-level documentation role homes of
every governed repository, the documents a repository is required to hold, the design owner with
the anchors it owns, and the projections that link to it with their anchor. The audit,
design-integrity and docs-health checks SHALL read these from the declaration and SHALL hold no
second list of them.

#### Scenario: A gate checks the required documents

- **WHEN** repository audit checks for the required documents
- **THEN** it reads the paths from the paradigm's `[documents]` declaration
- **AND** a required path that is absent is reported as missing, as before

#### Scenario: Design integrity checks the owner and its projections

- **WHEN** design integrity checks the design owner's anchors and the projections that link to it
- **THEN** the owner path, its anchors, the projection paths and the projection anchor come from the
  paradigm's `[documents]` declaration

#### Scenario: The declared values reproduce the earlier constants

- **WHEN** the paradigm is loaded
- **THEN** its required documents, design owner, owner anchors, projections and projection anchor
  equal the values the gates held before this requirement
- **AND** no gate changes its verdict on any repository

#### Scenario: Role homes are declared and not yet enforced

- **WHEN** the paradigm is loaded
- **THEN** its role homes are `governance`, `architecture`, `reference`, `guides`, `decisions`,
  `research` and `plans`
- **AND** a first-level directory outside them is reported by no gate under this requirement
