## ADDED Requirements

### Requirement: Issue data is a ref kind that a push may extend and ETHOS never publishes

`refs/bugs/<64-hex>` and `refs/identities/<64-hex>`, where the issue carrier keeps issues and their
authors, SHALL resolve to the issue-data kind. Push admission SHALL admit a creation or a
fast-forward of one to a declared peer only when every commit it adds has the carrier's tree shape
and no protected peer identity, and SHALL refuse a deletion or a rewrite of one. ETHOS's own
publication SHALL never target or lease an issue-data ref.

#### Scenario: A push of carrier data passes

- **WHEN** a push to a declared peer creates or fast-forwards `refs/bugs/<64-hex>` or
  `refs/identities/<64-hex>`, and every commit it adds has the carrier's tree shape
- **THEN** push admission SHALL admit the update and report its ref kind and role as issue data
- **AND** it SHALL apply no commit-message, signature or baseline rule to those commits

#### Scenario: A commit outside the carrier's shape is refused

- **WHEN** a commit that such a push adds has a tree other than the carrier's: for an issue, the
  blobs `ops` and `version-<n>` and optionally `edit-clock-<n>` and `create-clock-<n>`, and at most
  an `extra` tree of blobs; for an author, the one blob `version`; and a tree missing `ops` or
  `version-<n>`, or an empty one, is outside it
- **THEN** push admission SHALL refuse the update before any remote write, naming the ref and the
  commit

#### Scenario: Issue data that names a protected peer is refused

- **WHEN** `peer_identity.mode` is `required` and a commit that such a push adds holds a fed literal
  of a protected peer in any of its blobs
- **THEN** push admission SHALL refuse with the same `peer_identity_literal` gap that a branch push
  gets, read under the mode of the accepted branch's profile
- **AND** when the accepted branch cannot be resolved, or its profile at that branch cannot be
  read, it SHALL refuse with `issue_data_policy_unread` rather than pass, because no mode can be
  read

#### Scenario: A rewrite or a deletion of issue data is refused

- **WHEN** a push deletes an issue-data ref, or moves one to a commit that does not descend from
  the peer's current value
- **THEN** push admission SHALL refuse the update before any remote write

#### Scenario: A malformed issue ref name stays unknown

- **WHEN** a push targets `refs/bugs/x`, `refs/bugsy/x` or `refs/notes/commits`
- **THEN** push admission SHALL refuse it as an unknown ref before any remote write

#### Scenario: ETHOS never publishes issue data

- **WHEN** a publication request names an issue-data ref as its target
- **THEN** publication SHALL refuse it before any remote write
- **AND** a publication of branches and tags SHALL never lease an issue-data ref

## MODIFIED Requirements

### Requirement: Publication semantics have one owner per layer

The peer collection SHALL alone own topology; one typed full-ref resolver SHALL
own kind/role; one TransitionPlan compiler SHALL bind local objects, proof
Attestation, exact targets and effects; one Git executor SHALL own live remote
observation, exact CAS, readback and partial-effect Attestation. CLI and hooks
SHALL consume these owners, not recreate branch parsing, proof selection, peer
reconciliation or object-identity policy.

#### Scenario: public command and hook inspect one target

- **WHEN** `ethos publish` and pre-push evaluate the same target ref and local object
- **THEN** they SHALL project the same ref kind, lifecycle role, proof authority, and required gaps
- **AND** a missing proof SHALL name one executable
  `ethos prove --execute --expect-head <oid> --json` continuation

#### Scenario: public command and hook inspect issue data

- **WHEN** `ethos publish` and pre-push evaluate the same issue-data ref
- **THEN** both SHALL project the issue-data kind and role from the one resolver
- **AND** publish SHALL refuse it as a target ETHOS never publishes, while pre-push SHALL judge the
  push by the issue-data requirement

#### Scenario: observation projections are not mutation authority

- **WHEN** remote-tracking refs or provider status are displayed
- **THEN** those readers MAY describe current observations
- **AND** they SHALL NOT authorize or alter an exact-CAS publication effect

#### Scenario: several peers use one provider

- **WHEN** peer IDs and Git remotes are unique but provider labels repeat
- **THEN** topology SHALL remain valid
- **AND** each peer SHALL be independently observed and admitted

#### Scenario: no remote peer is declared

- **WHEN** local verification and installation commands are valid and peers are empty
- **THEN** local publication readiness SHALL remain valid
- **AND** no remote observation or hosted claim SHALL be manufactured
