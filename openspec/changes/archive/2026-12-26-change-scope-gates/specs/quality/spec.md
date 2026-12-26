## ADDED Requirements

### Requirement: Changed-scope gate selection fails closed

When `ethos plan --changed` observes changed paths, it SHALL select the complete gate set a full
proof runs for the repository whenever a changed path matches no active rule, the rule set
reports a compilation gap, or a matched rule's required gate does not resolve. Only when every
path matches, every gate resolves and no gap exists may the selection narrow.

#### Scenario: A changed path matches no rule

- **WHEN** one observed changed path matches no active rule's path patterns
- **THEN** the plan selects the complete gate set for the repository
- **AND** the result names that path as unmatched

#### Scenario: The rule set has a compilation gap

- **WHEN** the repository's compiled rule set reports any compilation gap
- **THEN** the plan selects the complete gate set
- **AND** the result names each compilation gap

#### Scenario: A matched rule's gate does not resolve

- **WHEN** a matched rule names a required gate that resolves to no declared gate definition
- **THEN** the result reports a compilation gap naming the rule and gate
- **AND** the plan selects the complete gate set

#### Scenario: Every changed path matches a rule

- **WHEN** every observed changed path matches at least one active rule and the rule set has no
  compilation gap
- **THEN** the plan selects only the gates of the matched rules and of their declared consumers

#### Scenario: No changed path is observed

- **WHEN** fresh Git observation reports zero changed paths
- **THEN** the existing empty-scope result stands: no gate is selected and the result is not the
  complete gate set

### Requirement: Gate selection closes over declared consumer relationships

A rule SHALL be able to declare the rule ids whose subjects it consumes. A changed path that
selects a rule SHALL select, transitively, every rule that declares it as consumed, and the
gates of all such rules SHALL be required. Each required gate SHALL name the rule or rules that
selected it and whether it was selected directly by a path match or through a consumer
relationship. A consumer declaration that names a rule identity absent from the resolved rule
set SHALL be a compilation gap.

#### Scenario: A consumer of a changed rule is selected

- **WHEN** a changed path matches rule A and rule B declares that it consumes rule A
- **THEN** the gates of both A and B are required
- **AND** B's requirements name the consumer relationship with A

#### Scenario: Consumer relationships are transitive

- **WHEN** a changed path matches rule A, rule B consumes A, and rule C consumes B
- **THEN** the gates of A, B and C are required

#### Scenario: Conflicting rule identities are not a partial rule selection

- **WHEN** active rule definitions repeat a rule id
- **THEN** the plan selects the complete gate set and reports the rule identity gap
- **AND** the result exposes no partial executable rule selection

#### Scenario: A consumer names an unknown rule

- **WHEN** a rule's consumer declaration names a rule id absent from the resolved rule set
- **THEN** the compiler reports a compilation gap naming the declaration
- **AND** the plan selects the complete gate set without a partial executable selection

#### Scenario: A cycle of consumer declarations

- **WHEN** rules declare consumer relationships that form a cycle
- **THEN** the closure terminates and selects each rule in the cycle once
