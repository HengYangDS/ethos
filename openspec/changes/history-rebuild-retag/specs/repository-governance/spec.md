## MODIFIED Requirements

### Requirement: Rebuild readiness proves discovered completeness before any effect

Rebuild readiness SHALL walk the originals of every declared ref once, check main against dev and
every per-peer state, compute the rebuilt image in memory, write nothing and report only by count
and fixed gap name. It SHALL refuse every discovered span or local feed value that the record
neither declares nor retains, every undeclared local ref or declared ref in another state, and every
`retag` or `keep` ref that could not publish afterwards.

#### Scenario: Readiness writes nothing and names no value

- **WHEN** rebuild readiness runs with a record and the key
- **THEN** it walks the originals of every declared ref once and computes the rebuilt image in
  memory
- **AND** it writes no object, ref, record, observation or side repository, and its report holds no
  declared item

#### Scenario: A discovered span that no entry covers refuses

- **WHEN** the walk discovers, in a blob or a message, a host with or without a scheme and port, a
  path after a host or an scp colon, a module path's first element, an encoded path, a merge-request
  citation with its `!<n>`, or an ID-context hit, and the record neither declares nor retains it
- **THEN** readiness refuses by a fixed gap and count

#### Scenario: History that the walk cannot see refuses

- **WHEN** the repository is shallow, holds `info/grafts`, or has a linked worktree whose HEAD is
  detached or that holds a per-worktree ref
- **THEN** readiness refuses by a fixed gap, since the main worktree's ref listing does not show
  that history
- **AND** replace refs change nothing, since ETHOS reads objects with replacement disabled

#### Scenario: Quoted original IDs are counted

- **WHEN** a message or a blob that a declared old value reaches quotes the ID of a rewritten commit
  or tag
- **THEN** readiness counts the quoted IDs per object by kind, never by value

#### Scenario: A feed value that no entry covers refuses

- **WHEN** an object that a declared old value reaches holds a value of the local peer feed, current
  or former, that no entry declares or retains
- **THEN** readiness refuses by a fixed gap, as the push check would refuse that value at
  publication

#### Scenario: Refs must match the record

- **WHEN** a local ref outside the allowlist is undeclared, a declared ref is in another state, main
  differs from dev, a peer's state differs from the declared one, or an affected ref is declared
  `keep`
- **THEN** readiness refuses by a fixed gap

#### Scenario: A ref that could not publish refuses before anything is deleted

- **WHEN** a `retag` ref has a valid `release.promote` record that names a maintenance base, its
  transformed tag message names a private address, its original qualification cannot be verified
  although its record exists, or a `keep` ref is one that ETHOS cannot publish
- **THEN** readiness refuses by a fixed gap
- **AND** it judges a `retag` ref's release-tag policy as the verified image of its original
  qualification, never under today's CHANGELOG grammar

#### Scenario: A retag without a release record is admitted

- **WHEN** a `retag` ref has no `release.promote` record, its target is an affected commit and its
  transformed message names no private address
- **THEN** readiness admits it, since the record's own declaration authorizes the re-creation
- **AND** it refuses that ref by a fixed gap as soon as its target is unaffected or its transformed
  message names a private address

### Requirement: A re-created release tag publishes on its original qualification

Publication SHALL qualify a re-created release tag by the proof that its original tag's release
record embeds, admitted as recorded on the original commit, only when one re-tag receipt binds the
exact tag object and its mapping still verifies; the original proof's set member SHALL NOT be
required. A re-created tag without a receipt SHALL keep the current policy.

#### Scenario: A re-created tag under a later policy

- **WHEN** a re-created tag is published after the policy changed and the original proof's set
  member has ended
- **THEN** publication admits the original release record's proof and the peer receives the
  re-created tag

#### Scenario: A re-created tag without its receipt

- **WHEN** no re-tag receipt binds the re-created tag object
- **THEN** its publication is judged under the current policy, and without a current proof it
  refuses before any peer changes

## ADDED Requirements

### Requirement: A rebuild record authorizes the re-tag of a tag without a release record

A rebuild whose record declares a `retag` ref whose original has no `release.promote` record SHALL
re-create that tag in its apply, keeping the original's name, tagger, date and message, and its
result SHALL record the exact original and re-created tag objects. The record's own declaration,
landed through its Change, is the authorization.

#### Scenario: A tag without a release record is re-created by its rebuild

- **WHEN** the record declares `retag` for an annotated tag whose original has no release record and
  whose target an affected commit is
- **THEN** readiness reports `ready_to_rebuild` and the apply re-creates the tag on the mapped
  commit
- **AND** the result records the original and the re-created tag object and no tag is retired

#### Scenario: A maintenance release still admits only retire

- **WHEN** the original's release record names a maintenance base
- **THEN** readiness refuses the `retag` by a fixed gap that names the ref and points to `retire`

### Requirement: A re-tag accepts the historical identity its tag objects carry

`ethos land --retag` SHALL resolve the identity of the original and re-created tag objects through
the historical identity reader, and the asking checkout's head through today's profile. When both
tag objects carry one historical identity and the head carries the current identity, the plan SHALL
be admitted. The re-tag receipt SHALL record the tag objects' historical identity and the head's
current identity. Any other disagreement SHALL refuse with
`git_effect_repository_identity_mismatch`.

#### Scenario: A renamed repository re-creates a tag from an older identity

- **WHEN** the original tag object and its mapped target carry historical identity A, and the
  accepted head carries the current identity B
- **THEN** the plan is admitted and the tag is re-created
- **AND** the receipt records identity A and identity B

#### Scenario: The two tag objects carry different identities

- **WHEN** the original tag object carries identity A and its mapped target carries identity C
- **THEN** the tag refuses with `git_effect_repository_identity_mismatch`
- **AND** no ref moves

#### Scenario: The asking head is not under the current identity

- **WHEN** the asking checkout's head carries an identity other than today's profile identity
- **THEN** the tag refuses with `git_effect_repository_identity_mismatch`

### Requirement: A tag object without a profile carries the accepted line's identity

`ethos land --retag` SHALL read a tag object whose tree carries no profile as the accepted line's
identity where that object predates adoption, and SHALL refuse
`release_retag_tag_identity_unreadable` when the profile it carries cannot be read. The receipt
SHALL record the identity read.

#### Scenario: A tag object that predates adoption

- **WHEN** the original tag object and its mapped target were made before the accepted line
  carried a profile, and the accepted head carries today's profile identity
- **THEN** the plan is admitted on the accepted line's identity
- **AND** the receipt records that identity

#### Scenario: A tag object whose own profile cannot be read

- **WHEN** the original tag object's tree carries a profile that the historical reader cannot read
- **THEN** the tag refuses with `release_retag_tag_identity_unreadable`
- **AND** no ref moves

### Requirement: A rebuilt tag without a release record publishes on its rebuild record

Publication SHALL admit a re-created release tag that a verified rebuild moved when no release
record names the original's commit, qualifying it by the rebuild's applied result and verified
pairs and never judging it under today's CHANGELOG grammar. A tag whose rebuild is not applied, or
whose re-created object does not carry the rebuild's verified relation, SHALL keep the current
policy.

#### Scenario: A rebuilt tag whose original has no release record

- **WHEN** a verified rebuild re-created a tag, its result names the original and the re-created tag
  objects, and no release record names the original's commit
- **THEN** publication admits the re-created tag on the rebuild's applied result and verified pairs

#### Scenario: A re-created tag that no applied rebuild names

- **WHEN** the tag's re-created object carries no applied rebuild's verified relation and no release
  record qualifies it
- **THEN** publication refuses it under the current policy before any peer changes
