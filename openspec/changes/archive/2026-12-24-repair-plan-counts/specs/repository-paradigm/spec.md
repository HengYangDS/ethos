## ADDED Requirements

### Requirement: The repair preview states the size of its plan

The result of `ethos lane repair-paradigm` SHALL state in its summary how many edits it plans or
wrote, how many gaps they repair and how many gaps it leaves to judgment.

#### Scenario: A plan larger than the result's bound

- **WHEN** the plan's edits are moved out of the bounded result into the file that it names
- **THEN** the summary on the screen still states the three counts
- **AND** each count equals the length of its list in that file
