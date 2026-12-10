## ADDED Requirements

### Requirement: The product's own repository is judged by its own format policy

A repository whose package manifest declares the running distribution SHALL be judged by its own
format policy file, under a source runner and an installed runtime alike, and that file SHALL NOT
be read as a byte-bound carrier increment. Any other repository's file at the same path SHALL
remain an increment that declares only byte-bound carriers.

#### Scenario: An installed runtime checks the product's own repository

- **WHEN** an installed runtime runs a format gate or `ethos lane format --check` on a tree whose
  package manifest declares the running distribution
- **THEN** the tree's own format policy selects and checks its files
- **AND** the result equals that of a source runner on the same tree

#### Scenario: An adopter's increment declares more than carriers

- **WHEN** a repository whose package manifest declares another distribution has a format policy
  file with any table other than its byte-bound carrier rows
- **THEN** the format gates refuse it with `format_selection_increment_invalid`
