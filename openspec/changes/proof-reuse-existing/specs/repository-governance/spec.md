## ADDED Requirements

### Requirement: An executed proof reuses an admitted proof of its exact HEAD

An executed proof of the repository scope SHALL consult proof admission for its exact HEAD before
its gates, once it holds the proof slot, and before it records. A current proof that binds the
plan's Commitment and policy SHALL be reported as proven, and no second proof SHALL be recorded.
Proofs that admission reports as `contradiction` SHALL block the run, and it SHALL record nothing.

#### Scenario: An admitted proof answers the run

- **WHEN** `ethos prove --full --execute` runs for a HEAD whose admission selects a proof with
  the plan's Commitment and policy
- **THEN** the result is `state=proven` naming that proof's identity and its own objective
- **AND** no gate runs and no second proof Attestation is recorded

#### Scenario: The source differs from the proven commit

- **WHEN** the worktree or the index of a proven HEAD holds an edited, staged or untracked change
- **THEN** the run blocks with `proof_execution_source_mismatch` and names no earlier proof

#### Scenario: The proof was made in a lane that has ended

- **WHEN** a run outside a Work Lane meets a proof whose lane retired or whose Lease lapsed
- **THEN** it is answered as publication reads that proof, and records no second one

#### Scenario: Another run records its proof meanwhile

- **WHEN** another run records a proof of the HEAD while this run waits for the proof slot or runs
  its gates
- **THEN** this run reports that proof and records none
- **AND** the result says what this run did: a note that its readiness gates had passed, or the
  checks and comparisons of the gates it ran

#### Scenario: Contradictory current proofs stop another proof

- **WHEN** `ethos prove --full --execute` runs for a HEAD whose current proofs admission reports
  as `contradiction`
- **THEN** the result is `block` with `contradiction`, and its next action is a new commit
- **AND** no proof Attestation is recorded

#### Scenario: The request is not the one that was proven

- **WHEN** the admitted proof binds a different Commitment or policy than the plan, or the request
  names another scope or selects gates
- **THEN** the run goes on to its gates, and neither that proof nor a contradiction answers it

#### Scenario: Retirement needs the proof that a run no longer repeats

- **WHEN** a superseded lane retires from the accepted root, whose HEAD was proven in a lane that
  has since retired
- **THEN** retirement accepts that proof as publication does

#### Scenario: Admission refuses the proofs that retirement reads

- **WHEN** a superseded lane retires from the accepted root or under a successor lane, and
  admission refuses the proofs of that root's HEAD
- **THEN** retirement blocks with every reason that admission gives
- **AND** for `contradiction` its next action is a new commit at the head that absorbs the lane
