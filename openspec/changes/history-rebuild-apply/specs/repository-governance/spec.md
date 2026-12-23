## MODIFIED Requirements

### Requirement: Bounded accepted signature replacement

ETHOS SHALL admit replacement only from the current accepted policy, explicit authorization, exact
selected corrections with verified originals, trusted signed replacements, selected ref
coordinates and clean linked worktrees. Each effect SHALL recheck its own preconditions. Existing
effect evidence SHALL support recovery without becoming reusable authorization.

#### Scenario: Select only required local refs

- **WHEN** current policy identifies the accepted ref and coupled local projections
- **THEN** the plan binds every selected ref to its observed old and desired OID
- **AND** independent release, topic and remote refs remain unchanged
- **AND** an unrelated candidate OID is neither overwritten nor silently included

#### Scenario: Trust and payload are independent conditions

- **WHEN** a replacement has a trusted signature but different preserved bytes
- **THEN** repair rejects it
- **AND** an equal payload with an untrusted signature is also rejected

#### Scenario: Drift blocks the next effect

- **WHEN** a bound ref, policy, trust input, index or linked worktree has changed
- **THEN** the next affected mutation is rejected with the precise coordinate
- **AND** already observed effects remain accurately reported

#### Scenario: Partial worktree synchronization recovers safely

- **WHEN** selected refs moved but one linked worktree could not synchronize
- **THEN** the result identifies completed and remaining effects
- **AND** recovery re-observes refs and worktrees before continuing
- **AND** unrelated content and refs remain unchanged

### Requirement: A rebuild record declares every ref and each peer's state

The record's `[refs]` SHALL declare every local ref outside the allowlist with its disposition, its
local old value and, per peer, its expected state: that value, a declared peer value or `absent`.
The dispositions SHALL be `rebuild` for branches, `retag` for annotated tags, `retire` for any ref
and `keep` for a ref that is not affected. A ref SHALL be affected when any object it reaches, its
own tag object included, holds a declared item or trailer.

#### Scenario: Every ref and each peer's state is declared

- **WHEN** an adopter lands a record for a repository whose peers hold some refs at other values or
  not at all
- **THEN** `[refs]` declares every local ref outside the allowlist with its disposition and local
  old value, and each peer's state as that value, a declared peer value or `absent`
- **AND** dev, main and candidate/dev are declared `at old`, since the record lands in `old` itself

#### Scenario: Allowlisted refs need no declaration

- **WHEN** the repository holds `refs/ethos/attestations-set`, the declared refs' remote-tracking
  refs, a `refs/remotes/<peer>/HEAD` that resolves to one of them, or a remote-tracking ref that
  holds a declared peer value
- **THEN** `[refs]` does not declare them, and every other local ref is declared

#### Scenario: A disposition with nothing to rewrite

- **WHEN** a `rebuild` or `retag` ref reaches no affected object
- **THEN** readiness refuses by a fixed gap
- **AND** a `retire` or a `keep` of such a ref is admitted

#### Scenario: A ref is affected through its own tag object

- **WHEN** a tag object's own message holds a declared item or trailer while its target is
  unaffected
- **THEN** the tag is affected, and readiness refuses its `keep` by a fixed gap
- **AND** readiness refuses its `retag` by a fixed gap that names the ref and points to `retire`,
  since a re-tag needs a mapped target

#### Scenario: A ref outside branches and tags can only retire

- **WHEN** the record declares a ref outside `refs/heads/` and `refs/tags/` that the allowlist does
  not cover, such as `refs/notes/*`, `refs/replace/*`, `refs/stash` or `refs/prefetch/*`
- **THEN** readiness admits only `retire` for it, and refuses any other disposition by a fixed gap

#### Scenario: A tag of a tag cannot be re-tagged

- **WHEN** a `retag` ref's tag object targets another tag object
- **THEN** readiness refuses by a fixed gap that names the ref and points to `retire`, since a
  re-tag re-creates one level on the peeled commit

#### Scenario: A lightweight tag can only retire

- **WHEN** the record declares a lightweight tag
- **THEN** only `retire` is admitted for it, since `retag` re-creates annotated tags and ETHOS
  publishes no lightweight tag

### Requirement: Rebuild reports carry no identity

No output, record, plan, cache file, next action or failure report of a rebuild SHALL hold a
declared item. Its failure reports SHALL drop stdout and stderr, and no Git argument it runs SHALL
carry a literal.

#### Scenario: Reports and arguments hold no value

- **WHEN** readiness, the apply, a rollback or a reader reports, records, caches, plans a
  next action or fails
- **THEN** none of them holds a declared item, a failure report holds no stdout or stderr, and no
  Git argument it ran carried a literal

## ADDED Requirements

### Requirement: A rebuild moves every declared ref in one transaction

The apply SHALL run locally, after readiness passes and the key matches every witness and count.
It SHALL write and sign the rebuilt commits and tag objects before any ref moves, then move every
`rebuild` branch and `retag` tag and remove every `retire` ref in one recorded transaction. A
later run SHALL continue a recorded attempt and SHALL NOT sign an object twice.

#### Scenario: Tags move with the branches

- **WHEN** the apply runs for a record with `rebuild`, `retag` and `retire` refs
- **THEN** one transaction moves each branch to its rebuilt commit and each tag to a new signed
  tag object, and removes each retired ref
- **AND** a new tag keeps its name and tagger byte for byte, targets the image of its original
  target, and carries the transformed message without the original's signature

#### Scenario: Quotes of rewritten objects follow

- **WHEN** a message or a file quotes the ID of a rewritten commit or tag, also of a commit on a
  parallel line that Git lists later
- **THEN** the rebuilt text quotes the image's ID at the same length
- **AND** a token that matches only an object that depends on the quoting one is kept and counted

#### Scenario: An interrupted apply continues

- **WHEN** an apply stopped after its attempt was recorded, before or after its refs moved
- **THEN** the next run continues from the recorded attempt instead of readiness
- **AND** it reuses every object that the stopped run signed

#### Scenario: A tag's own profile does not decide

- **WHEN** a moved, retired or restored tag holds a repository profile that today's reader refuses
  or that names another identity
- **THEN** the effect reads the repository's identity from the resulting accepted head alone

### Requirement: A rebuilt history holds no declared or discovered identity

Before any ref moves, the apply SHALL prove that nothing reachable from a rebuilt, re-created or
kept ref holds a declared item, a discovered span that no entry declares or retains, a
private-address match, or the ID of a rewritten object outside the record, except a match that it
kept and counted. It SHALL prove that every such ref is complete in the main object store alone.

#### Scenario: A failed proof moves nothing

- **WHEN** one of these properties does not hold for the rebuilt objects
- **THEN** the apply refuses by a fixed gap and no ref moves

### Requirement: Rebuild originals live in an owner-only side repository

The apply SHALL keep the originals in `<common>/ethos/rebuild/<id>/originals.git`, readable by the
owner only, without hooks, remotes or alternates either way, each declared old value under its own
ref. A reader SHALL attach it to one read-only Git process. ETHOS SHALL NOT delete it, and SHALL
say that originals are held locally while it exists.

#### Scenario: A wrong key leaves nothing behind

- **WHEN** the key does not match every witness and count
- **THEN** the apply refuses before any record or side repository exists

#### Scenario: The originals outlive garbage collection

- **WHEN** the owner runs `git reflog expire --expire=now --all` and `git gc --prune=now`
- **THEN** every declared old value stays readable from the side repository

### Requirement: Readers verify a rebuild without the key

Every reader of a repair SHALL read a completed rebuild through one owner, as pairs of rewritten
objects and an old and a new value for each ref. That owner SHALL verify the record's binding,
both signed records, and that parents, authors, committers and dates are conserved and only the
named objects differ. It SHALL verify once in a process and answer `unknown` without the
originals.

#### Scenario: A reader follows its own ref

- **WHEN** a reader asks for the original of a rebuilt branch, tag or commit
- **THEN** it receives that ref's or object's own pair, also off the accepted line

#### Scenario: A stale lane brings an original back

- **WHEN** a pushed or integrated range introduces an original commit that a rebuild replaced
- **THEN** admission refuses it with `commit_range_superseded_history:<commit>`

#### Scenario: An undeclared difference refuses

- **WHEN** a rebuilt commit differs from its original in a parent, author, committer or date, or
  an object differs that the result does not name
- **THEN** verification refuses by a fixed gap

### Requirement: A rebuild is undone by the inverse of its transaction

`--rollback` SHALL restore every declared old value in one recorded transaction, from the side
repository. It SHALL require every ref at its rebuilt value and every peer in the state that the
record declares. A rebuild that was undone SHALL read as not applied and SHALL NOT be applied
again under the same `id`.

#### Scenario: New work closes the way back

- **WHEN** a declared ref has left its rebuilt value
- **THEN** the rollback refuses and names the ref

#### Scenario: The new project stands at the old address

- **WHEN** a peer holds another state than the record declares, as a re-created project does
- **THEN** the rollback refuses and names the ref and the peer

#### Scenario: An undone rebuild stays undone

- **WHEN** a rebuild was rolled back and the rebuilt objects are gone
- **THEN** its records and the rollback's remain, and every reader still reads it as not applied
