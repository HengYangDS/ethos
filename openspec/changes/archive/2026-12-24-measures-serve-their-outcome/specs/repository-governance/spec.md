# repository-governance

## ADDED Requirements

### Requirement: Derived Measures Serve Their Protected Outcome

When a qualitative accepted obligation is carried by a derived countable threshold or gate,
the Change design SHALL name the protected outcome, how the measure can diverge from it, and
the direct observation judged by the consumer's own standard. Acceptance and review SHALL
check both. A passing measure whose direct observation shows the protected outcome degraded
SHALL NOT satisfy the obligation. A passing measure SHALL NOT override a required gate or
exact proof.

#### Scenario: A derived measure enters a Change

- **WHEN** an accepted qualitative obligation is carried by a derived countable threshold or
  gate
- **THEN** the Change design names the protected outcome, how the measure can diverge from
  it, and the direct observation judged by the consumer's own standard

#### Scenario: A passing measure hides a damaged outcome

- **WHEN** a derived measure passes while the direct observation shows the protected outcome
  degraded, including because the content or behavior carrying it was removed, shortened, or
  reshaped to meet the measure
- **THEN** the obligation is not satisfied and acceptance or review records the failure

#### Scenario: Acceptance or review checks the direct observation too

- **WHEN** a Change whose obligation is carried by a derived measure reaches acceptance or
  review with a passing measure result but no direct observation
- **THEN** acceptance or review does not accept the obligation as met until it checks the
  direct observation alongside the measure

#### Scenario: A passing measure meets a failing required gate or proof

- **WHEN** a derived measure passes while a required gate or exact proof fails
- **THEN** the required gate or exact proof still governs and the obligation is not
  satisfied by the passing measure

#### Scenario: Governed repositories receive the shared rule

- **WHEN** a governed repository receives the projected governance sources and the common
  OpenSpec authoring rules
- **THEN** the Product Design Contract states the rule, the agent rules and repository-work
  Skill route to it, and the common design rule requires a Change to apply it
