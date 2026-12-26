## ADDED Requirements

### Requirement: External link checking stays hosted

The `external-links` gate SHALL be hosted-only: it SHALL run in its hosted CI job and SHALL NOT
be a member of any repository's default or full proof set. A local proof SHALL neither run
`external-links` nor claim anything about external link reachability, and a hosted
`external-links` result SHALL remain hosted observation rather than repository proof.

#### Scenario: A proof set is resolved

- **WHEN** a repository's default or full proof set is resolved
- **THEN** `external-links` is absent from both sets
- **AND** the hosted CI projection carries an `external-links` job of its own.

#### Scenario: An external link is unreachable

- **WHEN** tracked Markdown links to an external address that does not resolve
- **THEN** the hosted `external-links` job reports the link
- **AND** the local full proof's verdict is the same whether or not that address resolves.

### Requirement: The scc gate reports complexity and has one owner

The size and complexity capability SHALL run through one ETHOS adapter fed by the
repository's `.config/checks/scc/scc.toml`, and a repository SHALL NOT run its own script that
invokes `scc` as a gate. The adapter's complexity output SHALL be a report item: it SHALL list
the reported files with their complexity scores and SHALL NOT refuse a repository on complexity
alone until a later Change declares a complexity threshold from a measured baseline.

#### Scenario: Complexity is recorded in the report

- **WHEN** the scc gate runs on a repository's tracked files
- **THEN** the gate's result lists each reported file's complexity score as a report item
- **AND** the gate's verdict does not refuse the repository on complexity.

#### Scenario: A repository runs its own scc gate

- **WHEN** a repository script invokes `scc` as a gate
- **THEN** the size and complexity capability is still the ETHOS adapter
- **AND** the repository's `.config/checks/scc/scc.toml` remains its only policy input.
