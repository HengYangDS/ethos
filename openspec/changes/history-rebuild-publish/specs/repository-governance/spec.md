## MODIFIED Requirements

### Requirement: A re-created release tag publishes on its original qualification

Publication SHALL qualify a re-created release tag by the proof that its original tag's release
record embeds, admitted as recorded on the original commit, only when one re-tag receipt or one
applied rebuild binds the exact tag object and its mapping still verifies; the original proof's
set member and the original objects SHALL NOT be required in the repository. A re-created tag that
neither binds SHALL keep the current policy.

#### Scenario: A re-created tag under a later policy

- **WHEN** a re-created tag is published after the policy changed and the original proof's set
  member has ended
- **THEN** publication admits the original release record's proof and the peer receives the
  re-created tag

#### Scenario: A re-created tag without its receipt

- **WHEN** no re-tag receipt binds the re-created tag object
- **THEN** its publication is judged under the current policy, and without a current proof it
  refuses before any peer changes

#### Scenario: A rebuild moved the tag

- **WHEN** an applied rebuild gave a release tag its object, and Git has collected the originals
- **THEN** publication admits the original release record's proof, as it does through a receipt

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

## ADDED Requirements

### Requirement: A rebuilt history publishes into empty peers

`ethos publish --rebuild <record>` SHALL publish what an applied rebuild moved: each tag by itself,
the oldest first, and then the accepted and release branches. Each step SHALL be one publication
with its own request, admission and Attestation. A peer that lacks any of these refs SHALL hold no
other branch or tag. No push SHALL replace an original of an applied rebuild at a peer.

#### Scenario: Tags go before the branches

- **WHEN** the apply runs with empty peers and a proof of the rebuilt accepted head
- **THEN** each peer receives every tag, the oldest first, and then the branches
- **AND** without that proof the run refuses before any peer changes

#### Scenario: A stopped run continues

- **WHEN** a run stopped after some of its steps
- **THEN** the preview counts what each peer still lacks, and the same command sends only that

#### Scenario: The old project still answers

- **WHEN** a peer holds a branch or tag that this rebuild did not publish, as the renamed old
  project does until a new project claims its address
- **THEN** the run refuses with `rebuild_peer_not_empty:<peer>` and no peer changes
- **AND** a publication of one ref and the pre-push hook refuse to replace an original there

#### Scenario: A rebuilt commit is not judged again

- **WHEN** a rebuilt branch or tag is pushed to a peer that has none of its commits
- **THEN** admission rests on the original acceptance, and no rebuilt commit counts as introduced

### Requirement: Records from before a rebuild stay readable

A reader of a record that names a commit from before an applied rebuild SHALL read it from the kept
originals once the repository no longer holds it. Only a process that writes nothing SHALL see them.

#### Scenario: Git collected the originals

- **WHEN** `git reflog expire --expire=now --all` and `git gc --prune=now` removed the originals
  from the repository
- **THEN** the accepted head's acceptance, a re-created tag's qualification and an archived Change's
  intent read as they did before
