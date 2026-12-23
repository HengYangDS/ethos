## ADDED Requirements

### Requirement: Runtime activation covers the hooks and the Lease store

ETHOS SHALL treat runtime selection, hook configuration and the Git-common
Lease schema as one activation transition. Successful activation SHALL leave
all three mutually readable; failed activation SHALL restore their exact prior
state. Later reclamation SHALL preserve successful activation and report its
independent completed, retained or deferred effects.

#### Scenario: A current store keeps its Leases

- **GIVEN** a Lease table of the current shape that holds rows
- **WHEN** hook installation activates a new runtime
- **THEN** every row stays as it was
- **AND** the new runtime can execute `ethos status --json` immediately.

#### Scenario: Activation fails after state migration is staged

- **WHEN** selector or hook configuration activation fails
- **THEN** the SQLite transaction rolls back
- **AND** selector bytes, Git configuration, database bytes and sidecar absence equal their
  pre-state.

#### Scenario: Successful activation has deferred reclamation

- **WHEN** the runtime, hooks and state have activated successfully but reclamation cannot finish
- **THEN** the result preserves the successful activation observation
- **AND** it reports the precise reclamation boundary without undoing completed effects
- **AND** it continues to `ethos status`, never to the installation that produced it.

### Requirement: A Lease store of another shape has one public recovery

ETHOS SHALL block before activation when the Lease relation has any shape but the current one,
and SHALL provide one explicit authorized reset command.

#### Scenario: The Lease relation has another shape

- **WHEN** the store's Lease table is of an earlier release's shape or of any other unknown one
- **THEN** installation performs no selector, hook configuration, or state effect
- **AND** status and install report `ethos hook install --reset-state --authorize --json` as the
  sole next action.

#### Scenario: Reset is authorized

- **WHEN** the operator executes the exact authorized reset command
- **THEN** only the obsolete Lease relation is replaced by the empty terminal relation inside the
  activation transaction
- **AND** existing Git refs and worktrees remain untouched and observable as unbound.

## REMOVED Requirements

### Requirement: Runtime activation includes Git-common state

**Reason**: Its first scenario migrates the first Lease table, which no governed repository holds
any more. The rest stands in "Runtime activation covers the hooks and the Lease store".

**Migration**: A repository that still holds that table installs 0.2.0 first, which migrates it.

### Requirement: Incompatible state has one public recovery

**Reason**: It speaks of projecting an earlier table. The recovery itself does not change and stands
in "A Lease store of another shape has one public recovery".

**Migration**: None; the authorized reset is the same command.
