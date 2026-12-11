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

### Requirement: The paradigm declares the document metadata and the vocabulary

The paradigm's `[documents]` table SHALL declare the metadata fields a page carries, the states and
roles the docs gates accept, and the states the state model reserves. The docs registry and the
docs-health check SHALL read them from the declaration. A repository's taxonomy SHALL replace the
declared states and extend the declared roles as it did before, and the reserved states SHALL stay
refused.

#### Scenario: The registry requires the declared fields

- **WHEN** the docs registry reads a page's front matter
- **THEN** it requires exactly the fields the paradigm declares

#### Scenario: A taxonomy narrows the declared states

- **WHEN** a repository's taxonomy declares `[states].allowed`
- **THEN** only those states, less the reserved ones, are accepted as before

#### Scenario: A declared role needs no taxonomy row

- **WHEN** a page declares a role the paradigm lists
- **THEN** the registry accepts it without an extension row in the taxonomy
