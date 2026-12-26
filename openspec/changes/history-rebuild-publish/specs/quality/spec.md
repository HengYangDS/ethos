## ADDED Requirements

### Requirement: The shared CI jobs can be started by hand

The common CI model SHALL let a person start the verification jobs of the accepted and release
branches on every forge that it renders, without a new push. A forge project that is re-created
receives its branches while CI is off, and switching CI on starts nothing for them.

#### Scenario: A re-created project verifies its branches

- **WHEN** a person starts a run for the accepted or the release branch from the forge's own page
- **THEN** the rendered GitHub workflow accepts the dispatch and runs its verification job
- **AND** the rendered GitLab file creates the pipeline and runs the protected verification jobs
