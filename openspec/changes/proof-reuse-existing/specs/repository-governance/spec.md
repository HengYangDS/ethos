## ADDED Requirements

### Requirement: An executed proof reuses an admitted proof of its exact HEAD

An executed proof SHALL consult proof admission for its exact HEAD before running any gate. When
admission selects a current proof whose Commitment and policy equal the plan this run compiled,
ETHOS SHALL report that proof as proven, SHALL run no gate and SHALL record no second proof.
When admission reports the HEAD's current proofs as `contradiction`, the executed request SHALL
fail with `contradiction` and SHALL record nothing.

#### Scenario: An admitted proof answers the run

- **WHEN** `ethos prove --full --execute` runs for a HEAD whose admission selects a proof with
  the plan's Commitment and policy
- **THEN** the result is `state=proven` naming that proof's identity
- **AND** no gate runs and no second proof Attestation is recorded

#### Scenario: Contradictory current proofs stop another proof

- **WHEN** `ethos prove --full --execute` runs for a HEAD whose current proofs admission reports
  as `contradiction`
- **THEN** the result is `block` with `contradiction`
- **AND** no proof Attestation is recorded

#### Scenario: A proof of another Commitment is not reused

- **WHEN** the admitted proof of the HEAD binds a different Commitment or policy than the plan
- **THEN** the executed run keeps proving the current plan
