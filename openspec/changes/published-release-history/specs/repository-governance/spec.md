## MODIFIED Requirements

### Requirement: Commit policy applies to exact introduced commit ranges

ETHOS SHALL compile the commit policy, the subject grammar and SSH signature with the tracked
`[commit_policy]` declaration, through the repository-policy owner, and apply it only to introduced
commits of a proposed ref update. A commit is introduced when the proposed commit reaches it and
neither the baseline nor, for a new proposal ref, the declared remote's release branch does. The
projection SHALL be provider-neutral, preserve the object format, and revalidate nothing outside
that range.

#### Scenario: Existing ref receives a normal fast-forward

- **WHEN** a non-delete update supplies readable remote and proposed commit
  objects
- **THEN** ETHOS validates each commit reachable from the proposed commit but
  not from the remote commit in deterministic oldest-first order
- **AND** commits already reachable from the remote commit are not revalidated.

#### Scenario: Existing ref receives a non-fast-forward update

- **WHEN** the proposed commit does not descend from the readable remote commit
- **THEN** ETHOS still reports and validates exactly the commits newly reachable
  from the proposed commit
- **AND** the existing topology and ref-movement policy independently decides
  whether the non-fast-forward effect is admissible.

#### Scenario: A new proposal ref has a trusted accepted baseline

- **WHEN** the remote object ID is the repository-native zero object ID and the
  target has proposal role
- **THEN** ETHOS resolves the declared remote's accepted ref as the trusted
  baseline and validates only the proposed commits that are introduced by the
  definition above
- **AND** it blocks if that baseline is absent, unreadable, or not an ancestor of
  the proposed commit.

#### Scenario: A new proposal ref includes published release-line commits

- **GIVEN** a candidate that contains commits reachable from the declared remote's release branch
  but not from its accepted ref
- **WHEN** a new proposal ref over that candidate is projected and probed
- **THEN** those commits are not introduced and are not revalidated
- **AND** every other introduced commit is validated in full.

#### Scenario: A commit outside the accepted ref and the release branch is still enforced

- **WHEN** a commit introduced by a new proposal ref is reachable from neither the declared
  remote's accepted ref nor its release branch
- **THEN** the commit policy applies to it in full
- **AND** a lane commit that breaks the policy still refuses the proposal ref.

#### Scenario: A new non-proposal ref has no trustworthy baseline

- **WHEN** the remote object ID is zero and no exact trusted baseline is supplied
  or derivable for the target
- **THEN** ETHOS fails closed with a baseline gap
- **AND** it does not substitute the root commit or scan all repository history.

#### Scenario: An accepted or release object is projected to an absent ref

- **WHEN** an accepted branch, release branch, or annotated release tag has a
  zero remote object ID
- **AND** the exact proposed commit has one valid accepted-closeout Attestation
- **THEN** ETHOS uses that Attestation's accepted pre-state as the trusted
  historical baseline
- **AND** local publication dry-run and the real pre-push transport validate the
  same introduced revisions without trusting another remote or an unrelated
  sibling ref.

#### Scenario: A delete update is observed

- **WHEN** the proposed object ID is the repository-native zero object ID
- **THEN** commit-range admission reports a no-range delete result
- **AND** it leaves deletion authority to the existing ref policy.

#### Scenario: An annotated tag is proposed

- **WHEN** either endpoint names an annotated tag object
- **THEN** range admission peels that endpoint to its exact commit before
  deriving introduced commits
- **AND** tag-object trust remains governed by the existing publication owner.

#### Scenario: Commit policy is absent or malformed at the proposed tip

- **WHEN** the proposed committed tree contains no `[commit_policy]` table
- **THEN** ETHOS applies the paradigm's subject grammar and SSH signature to the
  introduced range
- **AND** when the table is present but malformed, admission fails closed before
  returning a passing range result.
