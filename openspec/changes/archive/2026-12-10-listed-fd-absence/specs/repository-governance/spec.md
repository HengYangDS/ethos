## ADDED Requirements

### Requirement: A listed name the host answers as a bad descriptor is an observed absence

Before an adoption exit or a runtime generation reclamation resolves the paths that a process
listing names, a listed name that the host answers as a bad descriptor SHALL count as an
observed absence, never as an unknown observation.

#### Scenario: A listed command names another process's descriptor

- **WHEN** the process listing names a descriptor path that belongs to another process, and the host answers that the descriptor is bad
- **THEN** reclamation treats that path as absent and completes
- **AND** an adoption exit does not report the runtime use as unknown on that account
- **AND** any other host failure at a listed name still defers reclamation.
