## ADDED Requirements

### Requirement: The agent entry opens with the declared operating contract

A governed repository's root `AGENTS.md` SHALL carry, in its opening — the text before its first
`## ` heading — the one paragraph ETHOS declares, after whitespace normalization. The entry SHALL
keep its own heading and local sections around that paragraph, and SHALL remain the repository's
only agent entry. A repository ETHOS forms SHALL be written with the same paragraph. An absent
`AGENTS.md` SHALL remain the missing-document obligation's.

#### Scenario: The opening lacks the declared paragraph

- **WHEN** a governed entry's opening does not carry the declared paragraph after whitespace
  normalization
- **THEN** the paradigm reports the `agents-entry` gap
- **AND** its repair names the paragraph ETHOS declares

#### Scenario: A compliant opening keeps its local sections

- **WHEN** a governed entry opens with the declared paragraph and continues with that repository's
  own sections
- **THEN** the paradigm reports no `agents-entry` gap

#### Scenario: The paragraph follows the first local section

- **WHEN** a governed entry carries the declared paragraph only after its first `## ` heading
- **THEN** the paradigm reports the `agents-entry` gap

#### Scenario: A formed repository carries the blueprint

- **WHEN** `ethos adopt create` forms a repository under the product profile
- **THEN** the `AGENTS.md` it writes opens with the declared paragraph
- **AND** the formed repository reports no `agents-entry` gap
