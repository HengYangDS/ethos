# repository-governance

## ADDED Requirements

### Requirement: Derived Measures Serve Their Protected Outcome

When a qualitative accepted obligation is carried by a derived countable threshold or gate,
the Change design SHALL name the protected outcome, how the measure can diverge from it, and
the direct observation judged by the consumer's own standard. Acceptance and review SHALL
check both; a measure met by removing, shortening, or reshaping the content or behavior
carrying the outcome SHALL NOT satisfy the obligation, and a passing measure SHALL NOT
override a required gate or exact proof.

#### Scenario: A derived measure enters a Change

- **WHEN** an accepted qualitative obligation is carried by a derived countable threshold or
  gate
- **THEN** the Change design names the protected outcome, how the measure can diverge from
  it, and the direct observation judged by the consumer's own standard

#### Scenario: A passing measure hides a damaged outcome

- **WHEN** a derived measure passes while the direct observation shows the content or
  behavior carrying the protected outcome was removed, shortened, or reshaped to meet it
- **THEN** the obligation is not satisfied and acceptance or review records the failure

#### Scenario: Governed repositories receive the shared rule

- **WHEN** a governed repository receives the projected governance sources and the common
  OpenSpec authoring rules
- **THEN** the Product Design Contract states the rule, the agent rules and repository-work
  Skill route to it, and the common design rule requires a Change to apply it
