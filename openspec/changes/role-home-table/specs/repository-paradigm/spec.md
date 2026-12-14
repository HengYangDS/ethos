## MODIFIED Requirements

### Requirement: The paradigm declares the documentation role homes and required documents

The paradigm's `[documents]` table SHALL declare the seven first-level documentation role homes of
every governed repository, the place of each role, the documents a repository is required to hold,
the design owner with the anchors it owns, the projections that link to it with their anchor, and
each reader role with the whole page that role reads. The audit, design-integrity and docs-health
checks SHALL read these from the declaration and SHALL hold no second list of them.

#### Scenario: A gate checks the required documents

- **WHEN** repository audit checks for the required documents
- **THEN** it reads the paths from the paradigm's `[documents]` declaration
- **AND** a required path that is absent is reported as missing, as before

#### Scenario: Design integrity checks the owner and its projections

- **WHEN** design integrity checks the design owner's anchors and the projections that link to it
- **THEN** the owner path, its anchors, the projection paths and the projection anchor come from the
  paradigm's `[documents]` declaration

#### Scenario: The agent guidance reads whole declared pages

- **WHEN** the product emits the governed repository context
- **THEN** each source row carries the declared role, its whole page's path and digest, and that
  page's nonblank-line count
- **AND** a heading renamed on the page changes no role's content

#### Scenario: A reader row is incomplete

- **WHEN** a declared reader row lacks a role or a path, or two rows share one role
- **THEN** the paradigm refuses to load

#### Scenario: The declared values reproduce the earlier constants

- **WHEN** the paradigm is loaded
- **THEN** its required documents, design owner, owner anchors, projections and projection anchor
  equal the values the gates held before this requirement
- **AND** each declared reader role names the whole page that role read by heading before this
  requirement
- **AND** no gate changes its verdict on any repository

#### Scenario: Role homes are declared and not yet enforced

- **WHEN** the paradigm is loaded
- **THEN** its role homes are `governance`, `architecture`, `reference`, `guides`, `decisions`,
  `research` and `plans`
- **AND** a first-level directory outside them is reported by no gate under this requirement

#### Scenario: Each role has one home or is attached

- **WHEN** the paradigm is loaded
- **THEN** `policy` has the home `governance`, `explanation` has `architecture`, `reference` has
  `reference`, `how-to` and `tutorial` have `guides`, `decision` has `decisions`, `research`,
  `findings` and `evidence` have `research`, and `plan` and `progress` have `plans`
- **AND** `index`, `template` and `history` are attached roles
- **AND** no gate reports a page whose directory differs from its role's home under this
  requirement

#### Scenario: A role is left without a place or given two

- **WHEN** a declared role is in neither `role_home` nor `attached_roles`, is in both, or is
  attached twice; a role that is not declared is given a home or attached; a home is not one of the
  seven role homes; or a role home holds no role
- **THEN** the paradigm refuses to load with `paradigm_role_place_invalid`
