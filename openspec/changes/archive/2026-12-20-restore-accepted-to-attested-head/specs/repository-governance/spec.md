## ADDED Requirements

### Requirement: A recorded accepted restore admits one non-fast-forward return

The reference-transaction hook SHALL admit a non-fast-forward move of an accepted ref whose ref
intent carries operation `accepted.restore` only when one `effect:accepted-restore` Attestation
binds the intent's plan digest, the plan's update matches the moved pair (or its reversal before
the plan's `effect:git-ref-update` is recorded), and `new` validates as an accepted head. Every
other non-fast-forward move of an accepted ref SHALL remain refused.

#### Scenario: The recorded restore moves the accepted ref

- **WHEN** the authorized restore prepares the intent and records the matching
  `effect:accepted-restore` Attestation before the ref update
- **THEN** the hook admits the exact move to the attested head

#### Scenario: The reversal is admitted only before the effect is recorded

- **WHEN** the restore record exists without its `effect:git-ref-update` record and the executor
  reverses the accepted ref from the attested head back to `old`
- **THEN** the hook admits the reversed move
- **AND** once the `effect:git-ref-update` record exists the same reversed move blocks with
  `accepted_restore_effect_binding_invalid`

#### Scenario: A missing or mismatched record blocks

- **WHEN** an accepted-restore intent has no matching record, or its record's plan does not bind
  the moved pair
- **THEN** the hook blocks with `accepted_restore_effect_evidence_missing` or
  `accepted_restore_effect_binding_invalid`

#### Scenario: Other accepted moves stay refused

- **WHEN** an accepted ref moves to a head other than the candidate head without an
  accepted-restore record for that pair
- **THEN** accepted-advance admission still refuses it with the existing accepted-ref gaps
