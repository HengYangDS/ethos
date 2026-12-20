## ADDED Requirements

### Requirement: Accepted ref restore command

ETHOS SHALL expose `ethos lane restore-accepted` in preview and apply modes to return an accepted
ref that stands at an unattested local head to the latest accepted head that a validated closeout
or a completed signature repair attested. Preview SHALL write nothing and SHALL name one
authorized apply action and the coordinates it would move.

#### Scenario: Preview names the restore

- **WHEN** the accepted ref stands at a head with no validated accepted provenance and a closeout
  or completed signature repair attested an accepted head for that ref
- **THEN** preview reports the unattested head, the latest attested head, its Attestation id and
  the worktrees bound to the accepted branch
- **AND** it names one authorized apply command and moves no ref or worktree

#### Scenario: Nothing to restore or nothing attested is refused

- **WHEN** the accepted head already has validated accepted provenance, or no accepted head has
  been attested for the accepted ref
- **THEN** ETHOS refuses with `accepted_head_already_attested` or
  `accepted_restore_no_attested_head`
- **AND** it leaves the accepted ref and every worktree unchanged

#### Scenario: Stale coordinates or a bound worktree gap refuse

- **WHEN** `--expect-head` names another head than the accepted ref's, or a worktree bound to the
  accepted branch is dirty or holds overwrite-risking content
- **THEN** ETHOS refuses with `accepted_restore_head_mismatch` or the worktree gap prefixed
  `accepted_restore_`
- **AND** it writes nothing

### Requirement: Accepted restore applies through recorded evidence

An authorized apply SHALL require an unchanged accepted head, SHALL record one
`effect:accepted-restore` Attestation before the accepted ref moves, SHALL move the ref through
the Git effect executor, and SHALL sync the worktrees bound to the accepted branch. The report
SHALL name the replaced head and the restored head.

#### Scenario: Apply restores through recorded evidence

- **WHEN** an authorized apply runs with unchanged coordinates
- **THEN** ETHOS records one `effect:accepted-restore` Attestation, moves the accepted ref to the
  attested head and syncs the worktrees bound to the branch
- **AND** the report names the replaced head and the restored head

#### Scenario: Apply resumes worktrees left after the ref moved

- **WHEN** an earlier apply moved the accepted ref to the attested head and recorded its
  `effect:git-ref-update`, and a bound worktree still differs from that head
- **THEN** an authorized apply with `--expect-head` at the attested head records no second restore
  or effect, syncs the remaining worktree, and reports `accepted_restored` with the replaced head

#### Scenario: A bound worktree that cannot sync reports a partial transition

- **WHEN** the ref has moved to the attested head and syncing a bound worktree fails
- **THEN** the report blocks in state `partial_transition` with
  `accepted_restore_worktree_sync_failed:<path>` and names the resume apply command in
  `next_action`

#### Scenario: A second apply finds nothing to restore

- **WHEN** an apply has restored the accepted ref and the command runs again
- **THEN** it refuses with `accepted_head_already_attested` and moves no ref or worktree
