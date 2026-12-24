# repository-governance

## ADDED Requirements

### Requirement: Derived Measures Serve Their Protected Outcome

When a qualitative accepted obligation is carried by a derived countable threshold or gate,
the Change design SHALL name the protected outcome the measure approximates, how the two
can diverge, and the direct observation that shows the outcome survives. Acceptance and
review SHALL check that observation as well as the threshold; a threshold met by removing
or reshaping the protected result SHALL NOT satisfy the obligation, and the protected
outcome prevails when they conflict.

#### Scenario: A threshold enters a Change

- **WHEN** an accepted obligation is qualitative and a Change design or task carries it by
  a countable threshold or gate
- **THEN** the design names the protected outcome, how the threshold can diverge from it,
  and the direct observation that shows the outcome survives

#### Scenario: A passing threshold hides a damaged outcome

- **WHEN** a countable threshold passes while the direct observation shows the protected
  result was removed, shortened, or reshaped to meet it
- **THEN** the obligation is not satisfied and acceptance or review records the failure

#### Scenario: Governed repositories receive the shared rule

- **WHEN** a governed repository reads the projected governance sources
- **THEN** the Product Design Contract, agent rules, evidence rules, and repository-work
  Skill state that a derived measure is evidence for its protected outcome, not the goal
