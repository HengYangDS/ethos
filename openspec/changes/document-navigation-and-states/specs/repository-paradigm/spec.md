# Spec Delta: repository-paradigm

## MODIFIED Requirements

### Requirement: The paradigm declares the documentation role homes and required documents

The paradigm's `[documents]` table SHALL declare the seven first-level documentation role homes of
every governed repository, the documents a repository is required to hold, the design owner with
the anchors it owns, the projections that link to it with their anchor, and each reader role with
the whole page that role reads. The audit, design-integrity and docs-health checks SHALL read these
from the declaration and SHALL hold no second list of them.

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

### Requirement: The paradigm declares the document metadata and the vocabulary

The paradigm's `[documents]` table SHALL declare the metadata fields a page carries, the states and
roles the docs gates accept, and the states the state model reserves. The docs registry, docs
health and the repository audit SHALL read them from the declaration. A repository's taxonomy SHALL
replace the declared states and extend the declared roles as before, and a reserved state SHALL
stay refused. The declaration SHALL keep `subject`, `role`, `state` and `relations`.

#### Scenario: A page lacks a declared field

- **WHEN** docs health checks a page that lacks a metadata field the paradigm declares
- **THEN** it reports the page as missing metadata
- **AND** the repository audit reports a required document without that field

#### Scenario: A taxonomy narrows the declared states

- **WHEN** a repository's taxonomy declares `[states].allowed`
- **THEN** only those states, less the reserved ones, are accepted as before

#### Scenario: A declared role needs no taxonomy row

- **WHEN** a page declares a role the paradigm lists
- **THEN** the registry accepts it without an extension row in the taxonomy

#### Scenario: A declaration that drops an interpreted field does not load

- **WHEN** the declared metadata fields omit `subject`, `role`, `state` or `relations`, or a
  reserved state is also a declared state
- **THEN** the paradigm refuses to load

## ADDED Requirements

### Requirement: The page state vocabulary is the lifecycle

The declared page states SHALL be the lifecycle `canonical` and `archived`. The `[documents]` table
SHALL name each state that departs with the lifecycle state its page takes on, the docs gates SHALL
admit them while a reporting obligation names every page that still uses one, and SHALL stop
admitting them when that obligation is armed and the rows are removed. A page's state SHALL
describe its lifecycle only.

#### Scenario: A page still uses a departing state

- **WHEN** a page declares a state the declaration names as departing
- **THEN** the docs gates still accept it and the paradigm report names the page with a repair that
  writes the lifecycle state its declared row names
- **AND** its visible `Status:` paragraph follows in the same repair
- **AND** no gate's verdict changes while the obligation is reported

#### Scenario: A departing state names the state it becomes

- **WHEN** a declared departing row names a state that is not a declared lifecycle state, repeats
  another row's state, or names a declared or reserved state
- **THEN** the paradigm refuses to load

#### Scenario: The departing values are removed

- **WHEN** the departing rows are removed and its obligation armed
- **THEN** a page that still declares a departing state is refused

### Requirement: The design contract's links own which page is normative

Which page is normative for a subject SHALL be claimed by the design contract's links alone. A
document's front matter SHALL NOT claim subject ownership, and the design-owner and projection
checks SHALL read each page's state and its link to the owner, never a retired relation.

#### Scenario: A page still claims a subject

- **WHEN** a page carries the retired `relations.canonical_for` key
- **THEN** the paradigm report names the page with a repair that removes the key, leaving `relations`
  empty and valid when the key was its only relation
- **AND** the page's state and links are otherwise unchanged

#### Scenario: Design integrity reads state and links

- **WHEN** design integrity checks the design owner and its projections
- **THEN** the owner's front matter is `state: canonical` and each projection's is `state: canonical`
  with its `projects` relation
- **AND** no check requires or refuses the retired key
