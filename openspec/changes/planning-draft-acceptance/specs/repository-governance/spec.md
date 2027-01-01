## MODIFIED Requirements

### Requirement: Official spec-free Changes compile acceptance

A complete official planning graph with explicit `skip_specs: true` and no deltas SHALL compile deterministic, non-empty acceptance from official projections only. The metadata and each artifact the schema declares SHALL survive; checkbox progress SHALL not affect acceptance. A schema without a tasks artifact SHALL compile from what it declares. Bounded implementation admission SHALL require neither completed tasks, fake requirements, `commitment.toml` nor another tracked intent carrier.

#### Scenario: Planned spec-free Change is selected before implementation

- **GIVEN** the official OpenSpec projection declares `skip_specs: true`
- **AND** every artifact its schema declares is present and valid
- **AND** it contains no requirement deltas
- **AND** one or more implementation tasks remain incomplete where the schema declares tasks
- **WHEN** ETHOS compiles the selected Change
- **THEN** it produces one deterministic non-empty transient Commitment
- **AND** that Commitment can authorize bounded implementation paths through the ordinary current resolver.

#### Scenario: Task progress does not mutate acceptance identity

- **GIVEN** a valid spec-free Change whose task descriptions are unchanged
- **WHEN** task checkboxes advance from incomplete to complete
- **THEN** the compiled Commitment digest remains unchanged
- **AND** OpenSpec task progress remains available independently for proof and closeout admission.

#### Scenario: Completed spec-free Change is selected

- **GIVEN** a valid spec-free Change whose required tasks are complete
- **WHEN** ETHOS proves and archives the selected Change
- **THEN** its Commitment remains applicable through the attested official archive transition
- **AND** closeout does not reconstruct authority from archived task progress.

#### Scenario: A schema without tasks compiles acceptance from its declared artifacts

- **GIVEN** a valid Change whose schema declares proposal and design artifacts and no tasks artifact
- **AND** its declared artifacts are complete and it declares `skip_specs: true` with no deltas
- **WHEN** ETHOS compiles the selected Change
- **THEN** acceptance carries the Change and the digest of each declared artifact
- **AND** it carries no `openspec:specs:skipped` item and no tasks item
- **AND** a declared artifact that is absent or not done fails closed with the OpenSpec acceptance gap

#### Scenario: A schema without a specs artifact still declares the spec-free mode

- **GIVEN** a valid Change whose schema declares no specs artifact
- **AND** its metadata declares `skip_specs: true` with no deltas
- **WHEN** ETHOS compiles the selected Change
- **THEN** its Commitment carries each declared artifact
- **AND** without that declaration it fails closed with the OpenSpec acceptance gap

#### Scenario: Empty deltas are not implicitly accepted

- **WHEN** a Change has no requirement deltas but lacks the official spec-free declaration or a complete valid planning artifact graph
- **THEN** ETHOS fails closed with the exact OpenSpec acceptance gap
- **AND** no filename pattern, product category, compatibility carrier, task progress state, or archived directory grants authority.
