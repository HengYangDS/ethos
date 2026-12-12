# Delta: repository governance

## ADDED Requirements

### Requirement: Starter composition names its interpreter

The starter's package-manager steps SHALL name the interpreter that runs the product rather
than discovering one on the host.

#### Scenario: A host offers no interpreter to discover

- **WHEN** the Python library starter is composed where no Python is discoverable
- **THEN** the composition writes the starter's lock with the interpreter that runs the product
- **AND** no formation gap is reported
