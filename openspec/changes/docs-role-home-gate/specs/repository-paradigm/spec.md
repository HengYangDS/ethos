# Spec Delta

## ADDED Requirements

### Requirement: The documentation check reports a page outside its role's home

The documentation check SHALL compare each governed page under a documentation root with the home
of its declared role, read with the homes and the table from the paradigm's `[documents]`
declaration, and SHALL report a page whose first-level directory below that root differs from that
home, naming the page, its role and the expected home. A page directly in the documentation root
whose role has a home SHALL be reported the same way.

#### Scenario: A how-to page in a directory its role does not own

- **WHEN** a governed page declares role `how-to` and sits in a first-level directory other than
  `guides`
- **THEN** the check reports the page, its role and the home `guides`

#### Scenario: An evidence page outside the research home

- **WHEN** a page declares role `evidence` and sits outside `research`
- **THEN** the check reports the page, its role and the home `research`

#### Scenario: A page directly in the documentation root

- **WHEN** a page that declares a role with a home sits directly in the documentation root
- **THEN** the check reports it with its role and that home

#### Scenario: A conforming page

- **WHEN** a page's first-level directory is the home of its declared role
- **THEN** the check reports nothing for it

#### Scenario: An attached-role page

- **WHEN** a page declares `index`, `template` or `history`
- **THEN** the check compares no directory for it, under a role home or directly in the
  documentation root

#### Scenario: A page the declaration names by its path

- **WHEN** a page's path is one the declaration requires, the design owner, a reader page or a
  projection, and its directory differs from its role's home
- **THEN** the check reports nothing for it

#### Scenario: A role that a taxonomy adds with no home

- **WHEN** a page declares a role that the repository's taxonomy adds and the declaration gives
  that role no home
- **THEN** the check reports nothing for it

#### Scenario: The gap reports before it refuses

- **WHEN** a page is outside its role's home and the check's obligation is declared a reporting
  obligation
- **THEN** the status and proof results pass and name the gap under the reported gaps with its
  repair
- **AND** when the obligation is no longer a reporting one, the same gap is required and blocks
  the verdict
