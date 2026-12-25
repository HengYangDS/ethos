## ADDED Requirements

### Requirement: A proof refusal carries the repair of its gaps

A proof refused at the plan SHALL take its next action from the remediation table, then from the
registered repair of its first gap, and only then from the generic sentence; a focused proof whose
only refusals are unselected quality axes keeps `ethos prove --execute --json`. A gapped proof
result SHALL carry `data.remediation` with the remediation hints of its required gaps, in the
shape that `land` returns.

#### Scenario: The first gap has a registered repair

- **WHEN** `ethos prove --full` is refused at the plan with `quality_gate_undeclared:behavior`
- **THEN** its `next_action` is the registered repair of that code
- **AND** its `data.remediation` holds the hint for that gap

#### Scenario: The focused-axis next action stays

- **WHEN** a focused proof is refused only for quality axes that its selection did not cover
- **THEN** its `next_action` is `ethos prove --execute --json`

### Requirement: An axis the profile maps to no gate is refused as undeclared

When the repository's code correctness map names no gate for an axis of the code quality floor,
the proof policy SHALL report `quality_gate_undeclared:<axis>` for that axis. A mapped gate that
lacks a verifier for the axis SHALL report `quality_gate_verifier_missing:<axis>:<gate>`, and a
mapped gate whose evidence left subjects unclaimed SHALL keep `quality_obligation_unproven:<axis>`.

#### Scenario: Code subjects without a gate mapping

- **WHEN** a profile declares code subjects and maps no gate for `behavior` and `static-analysis`
- **THEN** the proof policy reports `quality_gate_undeclared:behavior` and
  `quality_gate_undeclared:static-analysis`
- **AND** the registered repair of each names the `[proof]` declaration in `.ethos/profile.toml`
