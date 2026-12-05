## ADDED Requirements

### Requirement: The common rules state where they take effect

The common rules SHALL take effect through the native instructions command, which injects an
artifact's declared rules into the instructions it returns. ETHOS SHALL keep them consistent and
parseable: each artifact's declared rules SHALL begin with the paradigm's common rules and hold
text items only, and the native validator SHALL keep the structure legal. What ETHOS does not prove
SHALL be stated where the rules are declared: that an author loads the instructions, and that the
prose is good.

#### Scenario: The boundary is stated with the rules

- **WHEN** the paradigm contract's OpenSpec rules are read
- **THEN** they state that the native instructions command injects them, and that loading the
  instructions and the prose's quality are outside what ETHOS proves

#### Scenario: A declared rule set departs from the common rules

- **WHEN** an artifact's declared rules do not begin with the paradigm's common rules for it, or
  hold an item that is not text
- **THEN** the paradigm reports the `openspec-rules` gap for that artifact
- **AND** its repair names the common prefix and the text-only condition
