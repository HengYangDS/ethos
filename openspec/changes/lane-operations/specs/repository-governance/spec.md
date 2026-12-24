## MODIFIED Requirements

### Requirement: Absorbed local resource retirement is independent of authoring role

ETHOS SHALL admit deletion-only retirement of an explicit local topic ref whose
exact HEAD equals or precedes accepted truth, regardless of authoring prefix.
Accepted, release and candidate resources remain excluded. Existing actor,
Lease, cleanliness, exact-CAS, readback and recovery obligations SHALL hold.
This path SHALL grant neither source-write authority nor remote-review cleanup.

#### Scenario: An absorbed unlinked topic ref predates current policy

- **WHEN** an authorized caller selects an exact unlinked, unleased topic ref
  absorbed by the exact current accepted HEAD
- **THEN** the public absorbed-ref retirement and installed reference-transaction
  hook admit the same exact deletion under current accepted policy
- **AND** the old object need not contain the current repository policy schema
- **AND** the command attests ref absence without changing repository roots.

#### Scenario: A clean linked topic worktree is already absorbed

- **WHEN** an authorized caller selects an exact clean linked topic worktree
  absorbed by accepted truth with no valid foreign Lease
- **THEN** public landed retirement removes only that worktree and ref through
  the existing observed retirement operation
- **AND** it preserves exact-generation Lease handling and resumable failures.

#### Scenario: An absorbed ref carries an expired Lease row

- **WHEN** an authorized caller selects an exact unlinked topic ref absorbed by
  the exact current accepted HEAD whose Lease row is expired
- **THEN** the preview admits the deletion and the apply revokes that exact
  expired row after the ref deletion, before it reports the retirement
- **AND** a row in any other state, or one whose coordinates changed before the
  effect, blocks with its state gap or `absorbed_ref_lease_drift` and deletes
  neither the ref nor the row.

#### Scenario: Eligibility does not grant arbitrary deletion

- **WHEN** the target is a repository root, dirty, not absorbed, held by a valid
  foreign Lease, or differs from the admitted exact coordinates
- **THEN** retirement blocks before destructive effects and preserves the target
- **AND** a bare ref deletion without prepared retirement intent cannot use this
  public retirement authority.

## ADDED Requirements

### Requirement: An expired Lease row without its Work Lane ref has one exact revoke

ETHOS SHALL revoke one expired Lease row only on the accepted root, by compare
of its lane ref, holder reference, generation and expiry, and only while no ref
of that lane name exists. The verb SHALL delete that exact row and its binding
through the existing Lease store owner and SHALL touch no ref, worktree or
other row.

#### Scenario: An expired row outlived its Work Lane ref

- **WHEN** the accepted root selects one expired Lease row whose lane ref is
  absent with all four coordinates exact
- **THEN** the preview names the apply and the apply deletes only that row and
  its binding

#### Scenario: A live, missing or still-referenced row is refused

- **WHEN** the row is valid, missing, or its lane ref still exists, or its
  coordinates differ, or the root is not the accepted root
- **THEN** the command blocks with `lease_not_expired`, `work_lane_missing_lease`,
  `lease_revoke_ref_present`, `lease_generation_stale` or
  `lease_revoke_requires_accepted_root`, and deletes no row.
