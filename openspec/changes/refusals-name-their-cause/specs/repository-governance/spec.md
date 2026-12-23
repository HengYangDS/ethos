## ADDED Requirements

### Requirement: A path closed by template drift is refused with the drift

While template drift of the selected Change is what limits prewrite to the drifted artifacts, the
refusal of any other path SHALL list, after the uncovered path, each heading gap of that Change.
This holds for a path outside the Change as for one inside it.

#### Scenario: A path outside the Change

- **WHEN** the selected Change's design lacks a template heading and nothing else blocks it
- **AND** prewrite asks for `CHANGELOG.md`
- **THEN** its required gaps hold the uncovered path and the missing heading with its Change and
  artifact
