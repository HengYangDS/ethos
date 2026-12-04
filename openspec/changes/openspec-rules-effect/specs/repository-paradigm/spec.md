## ADDED Requirements

### Requirement: The common rules state where they take effect

The common rules SHALL take effect through the native instructions command, which injects an
artifact's declared rules into the instructions it returns. ETHOS SHALL keep the declared rules
consistent and parseable, and the native validator SHALL keep the structure legal. What ETHOS does
not prove SHALL be stated where the rules are declared: that an author loads the instructions, and
that the prose is good.

#### Scenario: The boundary is stated with the rules

- **WHEN** the paradigm contract's OpenSpec rules are read
- **THEN** they state that the native instructions command injects them, and that loading the
  instructions and the prose's quality are outside what ETHOS proves
