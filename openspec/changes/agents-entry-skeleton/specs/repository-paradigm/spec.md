## ADDED Requirements

### Requirement: The agent entry opens with the declared operating contract

A governed repository's root `AGENTS.md` SHALL carry the one paragraph ETHOS declares in its
opening, after whitespace normalization. The opening follows a leading level-one title and ends at
the entry's first section heading; an entry with no heading opens at its first paragraph. The entry
SHALL keep its heading and local sections and SHALL remain the repository's only agent entry. An
absent `AGENTS.md` SHALL remain the missing-document obligation's.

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

- **WHEN** a governed entry carries the declared paragraph only after its first section heading
- **THEN** the paradigm reports the `agents-entry` gap

#### Scenario: A headingless entry adds text above the paragraph

- **WHEN** a governed entry has no heading and the declared paragraph follows other text, whether
  a paragraph, a list or a fence
- **THEN** the paradigm reports the `agents-entry` gap

#### Scenario: The paragraph is wrapped across lines

- **WHEN** a governed entry wraps the declared paragraph across several lines
- **THEN** the paradigm reports no `agents-entry` gap

### Requirement: A formed repository carries the declared paragraph

`ethos adopt create` SHALL write the entry document the paradigm declares, opening with the
declared paragraph.

#### Scenario: A formed repository carries the blueprint

- **WHEN** `ethos adopt create` forms a repository under the product profile
- **THEN** the entry document it writes opens with the declared paragraph
- **AND** the formed repository reports no `agents-entry` gap
