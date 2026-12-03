## ADDED Requirements

### Requirement: A release binding may name the peer that rehearses its releases

The release binding MAY declare `[release.rehearsal]` with the one key `peer`, whose value SHALL
be the identity of a declared publication peer with the `ci_cd` capability. The paradigm SHALL
report a table with another key, or a peer that the binding does not declare so, as
`release-binding`, and the repair SHALL leave it. A binding without the table SHALL be read for
no rehearsal and SHALL meet no gap for one.

#### Scenario: The table names a declared CI peer

- **WHEN** `.ethos/release.toml` declares `[release.rehearsal]` with `peer` naming a declared peer
  that has the `ci_cd` capability
- **THEN** the paradigm reports no gap for the table
- **AND** the repair of another unread `[release]` key keeps the table.

#### Scenario: The table names no declared CI peer

- **WHEN** the table's `peer` names no declared peer, or one without the `ci_cd` capability, or
  the table holds another key
- **THEN** the paradigm reports `release.rehearsal` as `release-binding`
- **AND** the repair plans no edit for it.

#### Scenario: A binding declares no table

- **WHEN** a release binding that protects release tags declares no `[release.rehearsal]`
- **THEN** the paradigm reports nothing for a rehearsal
- **AND** no command reads a forge for one.

## MODIFIED Requirements

### Requirement: The release table declares only what its readers consult

The release binding's `[release]` table SHALL declare only the keys that a reader consults,
whether or not the binding protects release tags: `mirror`, `upgrade_from`, the releases that a
release upgrades from, and `rehearsal`, the peer that rehearses its releases. The paradigm SHALL
report every other key as `release-binding`, and the repair SHALL delete such a key when it sits
on a line of its own, and the table once it declares nothing.

#### Scenario: A release table restates the version source

- **WHEN** `.ethos/release.toml` declares `[release]` with `version_source`, `tag_pattern` and
  `mirror`, and no protected release tags
- **THEN** the paradigm reports `version_source` and `tag_pattern`, and the repair deletes them and
  keeps `mirror`
- **AND** a `[release]` table left with no key is removed with the comments above it

#### Scenario: A multi-line value beside the mirror stays reported

- **WHEN** an unread `[release]` key holds a value that spans several lines beside `mirror`
- **THEN** the paradigm reports the key and the repair leaves it

#### Scenario: A release table records what the release upgrades from

- **WHEN** `.ethos/release.toml` declares `[release.upgrade_from]` and an unread key in `[release]`
- **THEN** the paradigm reports the unread key alone
- **AND** the repair deletes that key and keeps the recorded releases
