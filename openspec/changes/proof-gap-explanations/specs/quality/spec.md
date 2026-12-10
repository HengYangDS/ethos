## ADDED Requirements

### Requirement: A refused quality axis names the subjects its evidence did not claim

A proof that refuses a code-correctness axis SHALL carry, in `data.quality_obligation_detail`, for
that axis, the subjects the policy observed, the subjects the verifier's evidence claimed, the
subjects it left unclaimed and any it claimed beyond the declaration. The gap name
`quality_obligation_unproven:<axis>` SHALL keep its present form, so every existing reader of it
keeps its result.

#### Scenario: A declared source is measured by no evidence

- **WHEN** a proof's behaviour evidence claims fewer subjects than the policy observed for that axis
- **THEN** the proof refuses with `quality_obligation_unproven:behavior`
- **AND** `data.quality_obligation_detail.behavior.unclaimed` names each unclaimed subject
- **AND** its next action names that field and the evidence that must measure those subjects

#### Scenario: Every observed subject is claimed

- **WHEN** the verifier's evidence claims exactly the observed subjects of each axis
- **THEN** the proof carries no quality detail and refuses for no quality axis
