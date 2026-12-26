## MODIFIED Requirements

### Requirement: A refused quality axis names the subjects its evidence did not claim

A proof that refuses a code-correctness axis SHALL carry, in `data.quality_obligation_detail`, for that axis, the counts of the subjects the policy declared, the subjects the evidence claimed, the subjects it left unclaimed and any it claimed beyond the declaration, plus example subjects from each difference set. An axis whose code correctness map names no gate SHALL be refused as `quality_gate_undeclared:<axis>`; every other axis refusal keeps `quality_obligation_unproven:<axis>`.

#### Scenario: A declared source is measured by no evidence

- **WHEN** a proof's behaviour evidence claims fewer subjects than the policy declares for that axis
- **THEN** the proof refuses with `quality_obligation_unproven:behavior`
- **AND** `data.quality_obligation_detail.behavior` carries `unclaimed_count`, the number of declared
  subjects the evidence left unclaimed
- **AND** its `unclaimed` list holds an example of those subjects, short enough that the whole
  detail stays within the result budget's inline entry limit, so a reader learns what kind they are
- **AND** its next action names that field and the evidence that must measure those subjects

#### Scenario: An axis whose declaration is invalid

- **WHEN** an axis's declared subject list is missing, empty, holds a non-string or repeats a subject
- **THEN** the proof refuses with `quality_obligation_unproven:<axis>`
- **AND** `data.quality_obligation_detail` carries no entry for that axis, because the declaration
  itself is the repair

#### Scenario: Every observed subject is claimed

- **WHEN** the verifier's evidence claims exactly the declared subjects of each axis
- **THEN** the proof carries no quality detail and refuses for no quality axis

#### Scenario: An axis the profile maps to no gate

- **WHEN** the repository's code correctness map names no gate for an axis
- **THEN** the proof refuses with `quality_gate_undeclared:<axis>`
- **AND** its registered repair names the `[proof]` declaration in `.ethos/profile.toml`
