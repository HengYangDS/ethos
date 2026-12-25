## ADDED Requirements

### Requirement: Changed-scope plan explains each selected gate

When `ethos plan --changed --json` compiles required gates from observed changed paths, each
required gate SHALL carry at least one selection reason naming the rule that selected it and how:
a direct path match, a consumer relationship to another selected rule, or the complete-gate
fallback. The result SHALL carry the scope state: `narrowed`, `complete_unmatched_paths`, or
`complete_rule_gaps`, together with any unmatched paths and compilation gaps.

#### Scenario: A narrowed plan names each gate's reason

- **WHEN** every changed path matches an active rule and the plan selects a narrowed gate set
- **THEN** the result's scope state is `narrowed`
- **AND** each required gate reports the rule id and either its matched path or the consumer
  relationship that selected it

#### Scenario: A complete plan says why it could not narrow

- **WHEN** an unmatched changed path or a compilation gap forces the complete gate set
- **THEN** the result's scope state is `complete_unmatched_paths` or `complete_rule_gaps`
- **AND** the result lists the unmatched paths or compilation gaps
- **AND** each gate that no rule selected directly reports the complete-gate fallback as its
  reason
