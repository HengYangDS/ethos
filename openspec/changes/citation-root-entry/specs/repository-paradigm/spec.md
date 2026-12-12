## MODIFIED Requirements

### Requirement: The root carries only protocol entries

Every tracked root file and dot-directory SHALL belong to the paradigm root catalog: entry documents, Git and editor protocol files, Forge entries, the ETHOS, OpenSpec and agent roots, and the manifests, locks and runner entry of an applied ecosystem module. Non-dot root directories SHALL remain product-owned.

#### Scenario: Tool configuration sits at the root

- **WHEN** the root tracks `pytest.ini` or `.prettierrc.json`
- **THEN** the paradigm reports a misplaced configuration with its canonical `.config/` path.

#### Scenario: An agent-specific entry is tracked

- **WHEN** the root tracks `CLAUDE.md` or a host projection root such as `.claude/`
- **THEN** the paradigm reports an unadmitted root entry.

#### Scenario: A citation file is tracked at the root

- **WHEN** the root tracks `CITATION.cff`
- **THEN** the root catalog admits it as an entry document
- **AND** the paradigm reports no gap for it

#### Scenario: A citation file is absent

- **WHEN** a repository tracks no `CITATION.cff`
- **THEN** the paradigm reports no missing-document gap for it
