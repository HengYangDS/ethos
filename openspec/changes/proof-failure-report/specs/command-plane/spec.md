## ADDED Requirements

### Requirement: A failed check keeps its own message

An executed proof's failed check SHALL keep the gate's own message in its part's diagnostic: the
leading diagnostic's `error` when it carries one, else the first non-empty line of its captured
`stderr`, cut short with a marker past a bounded length. A captured `stdout` that carries a
provider's report SHALL NOT stand in for that message.

#### Scenario: A failed gate keeps its own message

- **WHEN** an executed proof's check fails and its leading diagnostic carries an `error` or a
  non-empty `stderr`
- **THEN** that check's diagnostic in the result carries the message and names the gate
- **AND** a message longer than the bound is cut and marked, while the artifact keeps the whole
  stream
- **AND** a provider gate's JSON `stdout` is not used as the message

### Requirement: A source refusal names both commits and its interpreter

A refusal raised because a check would run an implementation other than the admitted head's SHALL
name the commit the plan requires, the commit that answered, and the interpreter that ran. The
refusal's next action SHALL name the interpreter rather than a command that re-executes in another
runtime.

#### Scenario: A check source refusal names its two commits

- **WHEN** a check bound to the admitted head would run from another implementation
- **THEN** the result names the commit the plan requires, the commit that answered, and the
  interpreter that ran
- **AND** its next action names the interpreter and not a console that re-executes in the selected
  runtime
