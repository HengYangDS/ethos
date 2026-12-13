## ADDED Requirements

### Requirement: Issue data is a known ref kind that a push may extend and ETHOS never publishes

`refs/bugs/*` and `refs/identities/*`, where the repository's issue carrier keeps issues and their
authors, SHALL resolve to the issue-data kind, not to an unknown ref. Push admission SHALL admit a
creation or a fast-forward of an issue-data ref by name, judging none of its objects; it SHALL
refuse a deletion or a rewrite of one as it does today. ETHOS's own publication SHALL never target
or lease an issue-data ref.

#### Scenario: A push of issue data passes by name

- **WHEN** a push to a declared peer creates or fast-forwards `refs/bugs/<id>` or
  `refs/identities/<id>` with unsigned commits that have no message and no baseline
- **THEN** push admission SHALL admit the update and report its ref kind as issue data
- **AND** it SHALL judge none of the pushed objects

#### Scenario: A rewrite or a deletion of issue data stays refused

- **WHEN** a push deletes an issue-data ref, or moves one to a commit that does not descend from
  the peer's current value
- **THEN** push admission SHALL refuse the update before any remote write

#### Scenario: ETHOS never publishes issue data

- **WHEN** a publication request names `refs/bugs/<id>` or `refs/identities/<id>` as its target
- **THEN** publication SHALL refuse it before any remote write
- **AND** a publication of branches and tags SHALL never lease an issue-data ref

#### Scenario: A ref outside branches, tags and issue data stays unknown

- **WHEN** a push targets a ref such as `refs/notes/commits` or `refs/bugsy/x`
- **THEN** push admission SHALL refuse it as an unknown ref before any remote write
