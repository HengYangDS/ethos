## ADDED Requirements

### Requirement: A rebuilt object may take several originals

A rebuild SHALL accept several originals mapping to one rebuilt object when every pair is
conserved as "Readers verify a rebuild without the key" requires. A reader asking for the original
of a rebuilt object shared by several originals SHALL receive the smallest original ID, and the
mapping SHALL keep every pair.

#### Scenario: Many originals sharing one rebuilt object are accepted

- **WHEN** two or more originals rebuild to the same object and each pair keeps its header, tree
  and message as a rebuild may change them
- **THEN** the apply accepts the mapping and the result holds every pair

#### Scenario: A reader names one original deterministically

- **WHEN** a reader asks for the original of a rebuilt object that several originals map to
- **THEN** it receives the smallest original ID, whatever the pair order
- **AND** the relation's mapping still holds every pair

#### Scenario: A pair that is not conserved still refuses

- **WHEN** one original differs from its rebuilt image beyond what a rebuild may change
- **THEN** verification refuses by a fixed gap

### Requirement: Rebuild readiness reports merged twins before any write

Rebuild readiness SHALL report the count of rebuilt objects that more than one original maps to,
naming no value and writing nothing.

#### Scenario: Merged twins are counted

- **WHEN** several originals rebuild to one object
- **THEN** readiness reports their count
- **AND** it writes no object, ref, record or observation
