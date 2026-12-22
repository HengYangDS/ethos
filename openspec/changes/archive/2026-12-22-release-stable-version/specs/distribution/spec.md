## ADDED Requirements

### Requirement: A stable release follows the prerelease release path

A release run at a stable version tag `vX.Y.Z` SHALL assemble its assets and publish the
attested artifacts as a prerelease run does, and the forge release SHALL carry the prerelease
mark only when the tag carries a prerelease suffix. The hosted adopter journey SHALL qualify a
published stable release on every declared host.

#### Scenario: A stable release is published

- **WHEN** a release run publishes the tag `v0.2.0`
- **THEN** the assembly admits the tag and records the distribution version `0.2.0`
- **AND** the forge release is published without the prerelease mark
- **AND** the hosted journey runs for it and names it its subject.

#### Scenario: A stable predecessor is named

- **WHEN** a journey dispatch names an earlier published stable release as its predecessor
- **THEN** the journey admits it and upgrades from it with its rollback.
