## MODIFIED Requirements

### Requirement: Lease generation identity is complete across boundaries

Every status, handoff, retirement, receipt and effect SHALL bind a Lease by
exactly lane ref, holder identity, positive generation and expiry; the holder
identity is one the holding process itself can present, recorded at mint.
Incomplete or stale bindings SHALL fail. Lease SHALL NOT store any further ID,
fingerprint, Git coordinate, Commitment or workflow field. Git HEAD/tree,
package identity and effect evidence SHALL remain bound by native facts, content
identities and Attestations.

#### Scenario: A boundary omits or changes a Lease fact

- **WHEN** an otherwise matching Lease binding omits or changes lane ref, holder
  identity, generation, or expiry
- **THEN** ETHOS rejects the handoff, retirement, or mutation effect
- **AND** the current Lease and Git carriers remain unchanged.

#### Scenario: A caller declares another generation's holder label

- **WHEN** a process under another session of a declared agent runtime presents
  a holder label equal to the current Lease's holder
- **THEN** ETHOS reports the holder mismatch, admits nothing, and names the
  transfer or takeover that would make the caller the holder
- **AND** a Lease minted before the holder identity was recorded reports the
  missing identity and admits nothing until its holder rebinds or a takeover
  mints a new generation
- **AND** a rebind is admitted only to the session that the Lease's holder label
  names exactly
- **AND** a recorded holder identity that cannot be read names no session, so
  the Lease stays readable and its holder rebinds it.

#### Scenario: A caller without a derived identity presents the holder label

- **WHEN** a process whose lineage carries no agent runtime, or whose nearest
  agent runtime declares no session marker, presents the current Lease's holder
  label that names the runtime it runs under or, with no runtime observed, any
  label
- **THEN** ETHOS decides on that label alone and reports a declared or
  unavailable identity basis for the decision
- **AND** it does not claim that the caller was observed as the holder.

#### Scenario: A label names another runtime than the one observed

- **WHEN** a process whose nearest agent runtime is observed starts a lane,
  declares an actor or holder ref, or writes a lane under a ref whose runtime
  segment names any runtime other than the observed one
- **THEN** ETHOS refuses with `lease_holder_ref_names_another_runtime:<ref>`
  and names the runtime the caller runs under
- **AND** the rule holds for every runtime: the runtimes ETHOS observes are
  declared in one table, each with the variable it sets for its own session and
  none when it declares none, and a runtime added to that table is governed by
  the same rule without another check
- **AND** a caller with no agent runtime above it, and one whose ref names the
  runtime it runs under, are decided as before.

#### Scenario: The process table cannot be read

- **WHEN** a caller presents the holder label of a Lease that records a holder
  identity, and the platform's process table, an entry on the way to the
  caller's nearest agent runtime, or that runtime's environment cannot be read
- **THEN** ETHOS refuses the write and reports that the caller's identity is
  unavailable
- **AND** a Lease that records no holder identity is still decided on its label.

#### Scenario: Unavailable-holder recovery is admitted

- **WHEN** an accepted takeover authorization admits replacing one complete
  foreign Lease generation
- **THEN** ETHOS applies the same exact-generation transfer used by ordinary
  holder transfer
- **AND** no unavailable-holder wrapper or parallel destructive effect exists.

#### Scenario: Cross-host destination import is acknowledged

- **WHEN** the package target actor imports one verified handoff package
- **THEN** ETHOS creates one destination-local Lease generation
- **AND** its content-addressed acknowledgement binds the package identity and
  exact source Git facts separately from the destination lane ref, holder ref,
  generation, and expiry
- **AND** edited, incomplete, or non-target acknowledgements cannot authorize
  source revocation.

#### Scenario: Cross-host import fails after Lease acquisition

- **WHEN** destination restoration fails after the new Lease is acquired
- **THEN** ETHOS removes only the exact created Git carriers
- **AND** revokes only that exact Lease generation after carrier absence is
  proven
- **AND** uncertain compensation retains observable state and fails closed.

#### Scenario: The same content-addressed package is exported again

- **WHEN** the derived package directory already exists
- **THEN** ETHOS verifies and reuses the identical immutable package
- **AND** it never recursively deletes or replaces existing package content.
