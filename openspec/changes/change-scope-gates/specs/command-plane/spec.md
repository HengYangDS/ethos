## ADDED Requirements

### Requirement: Changed-scope plan explains each selected gate

When `ethos plan --changed --json` compiles required gates, a gate selected through a rule SHALL
name its rule and how it was selected (a direct path match or a consumer relationship); a gate
selected only by the fallback SHALL report the complete-gate fallback reason. The result SHALL
carry one scope state: `empty`, `narrowed`, `complete_unmatched_paths` or `complete_rule_gaps`;
`complete_rule_gaps` wins when gaps and unmatched paths coexist.

#### Scenario: A narrowed plan names each gate's reason

- **WHEN** every changed path matches an active rule and the plan selects a narrowed gate set
- **THEN** the result's scope state is `narrowed`
- **AND** each required gate reports the rule id and either its matched path or the consumer
  relationship that selected it

#### Scenario: Zero changed paths is the empty scope

- **WHEN** fresh Git observation reports zero changed paths
- **THEN** the scope state is `empty` and no gate is selected

#### Scenario: A complete plan says why it could not narrow

- **WHEN** an unmatched changed path or a compilation gap forces the complete gate set
- **THEN** the scope state is `complete_rule_gaps` when any compilation gap exists, and
  `complete_unmatched_paths` otherwise
- **AND** the result lists the unmatched paths or compilation gaps
- **AND** each gate that no rule selected directly reports the complete-gate fallback as its
  reason
