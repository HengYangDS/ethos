## ADDED Requirements

### Requirement: A conserved payload is superseded in a non-ancestral commit range

With no completed local repair provenance relating the readable remote head to the proposed commit,
a non-ancestral range SHALL take the remote-head reachable history as baseline. An introduced
commit whose unsigned payload equals a commit reachable from the remote head SHALL be superseded:
same tree, author, committer, message, parent count and positional parents. A superseded commit
SHALL skip subject grammar and identity judgement, and pass signature format and signer trust.

#### Scenario: A non-ancestral range conserves a baseline commit's payload

- **GIVEN** a non-ancestral range and no completed local repair provenance relating the remote
  head to the proposed commit
- **WHEN** a commit newly reachable from the proposed commit has the same tree, author, committer
  and message as a commit reachable from the remote head, the same parent count, and positionally
  corresponding parents
- **THEN** ETHOS reports exactly the commits newly reachable from the proposed commit and treats
  that commit as superseded
- **AND** the earlier requirement's full judgment of newly reachable commits yields to this rule
  for a superseded commit: its subject grammar and identity are not judged
- **AND** it still requires that commit's SSH signature to have the declared format and a trusted
  signer.

#### Scenario: A corrected or new commit in a non-ancestral range is judged in full

- **WHEN** a commit newly reachable from the proposed commit differs in tree, author, committer or
  message from every commit reachable from the remote head, including a commit whose identity or
  trailers were corrected
- **THEN** the commit policy applies to that commit in full
- **AND** a subject or identity violation refuses the range.

#### Scenario: A completed local repair provenance keeps its own rule

- **WHEN** a completed local repair provenance relates the remote head to the proposed commit on
  a non-ancestral range
- **THEN** the superseded-history rule does not apply
- **AND** the completed repair's verified replacement governs the range as before.

### Requirement: Tag targets and an unreadable remote head follow the superseded-history boundary

The superseded-history rule of "A conserved payload is superseded in a non-ancestral commit range"
SHALL apply to a tag target that does not descend from the readable remote tag commit, for the
commits it peels to; tag-object trust remains with the publication owner. An absent or unreadable
remote-head object SHALL keep the `commit_range_remote_unreadable` gap and apply no such rule; a
caller MAY fetch that exact object ID, after which the rule applies.

#### Scenario: A non-ancestral tag target follows the superseded-history rule

- **WHEN** a proposed tag target does not descend from the readable remote tag commit and its
  introduced commits conserve baseline payloads
- **THEN** the superseded-history rule applies to the commits the tag target peels to
- **AND** tag-object trust remains governed by the existing publication owner.

#### Scenario: The remote head object is unreadable

- **WHEN** the remote-head object is absent or unreadable from the local object store
- **THEN** commit-range admission reports the `commit_range_remote_unreadable` gap
- **AND** it does not apply the superseded-history rule or admit the range without that baseline.

#### Scenario: A fetched remote head object is judged by the rule

- **WHEN** a caller fetches the exact remote-head object ID and the object becomes readable
- **THEN** the range is judged under the superseded-history rule
