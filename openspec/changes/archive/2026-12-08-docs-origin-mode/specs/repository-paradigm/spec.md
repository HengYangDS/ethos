## ADDED Requirements

### Requirement: A retained original's mode verifies by its write and execute bits

The docs registry SHALL accept a declared original's mode when it grants no write to group or
others, carries no setuid, setgid or sticky bit, and carries an execute bit exactly when the origin
commit records the file executable; the read bits and the owner's write bit SHALL NOT decide it.
Any other mode SHALL be refused with the same retained-origin gap as changed bytes.

#### Scenario: A checkout under a strict umask

- **WHEN** a declared original that its commit records as not executable has mode 600 or 644, or
  one that its commit records as executable has mode 700 or 755, and its bytes equal its commit's
- **THEN** the docs registry verifies it

#### Scenario: A mode that others can write

- **WHEN** a declared original has mode 664, 646 or 666
- **THEN** the docs registry reports the retained-origin gap

#### Scenario: A special bit

- **WHEN** a declared original carries a setuid, setgid or sticky bit, such as mode 4755 or 1644
- **THEN** the docs registry reports the retained-origin gap

#### Scenario: Execute bits that contradict the commit

- **WHEN** a declared original that its commit records as not executable has mode 755, or one that
  its commit records as executable has mode 644
- **THEN** the docs registry reports the retained-origin gap

## MODIFIED Requirements

### Requirement: A verified retained original is not an authored document

An original that the docs registry verifies against the declared retained origins is not an
authored document: the front-matter, decision-record-name, authored-name and formatter rules
SHALL NOT apply to it, and the repair SHALL plan no edit of it. An original whose observation has a
gap, differs from its declaration or is missing SHALL keep every one of those rules.

#### Scenario: A verified original

- **WHEN** the native observer verifies a declared original's bytes and mode
- **THEN** the paradigm reports no front-matter, decision-record, authored-name or formatter gap
  for it, and `ethos lane repair-paradigm` plans no edit of it

#### Scenario: An original that does not verify

- **WHEN** a declared original's bytes changed, its mode does not verify, its origin commit does not
  exist, the taxonomy is malformed, or the original is declared without an observation
- **THEN** the paradigm judges it as an authored document

#### Scenario: An authored document

- **WHEN** a tracked document under the docs root is no declared original and has no front matter
- **THEN** the paradigm reports its front-matter gap
