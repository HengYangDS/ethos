## MODIFIED Requirements

### Requirement: A native attempt supplies its own observer

A native attempt that declares a Python runtime report SHALL give its command an
observer wheel derived from the invoking immutable runtime's verified wheel, as
one hashed direct reference in `ETHOS_NATIVE_OBSERVER_REQUIREMENT`, and SHALL
remove any inherited value. The observer wheel SHALL declare the observer's own
interpreter line, not the runtime's. The installed observer SHALL run one exact
Ruff argv from the session child and record that child's interpreter.

#### Scenario: An installed runtime runs a native gate

- **WHEN** an installed runtime starts an attempt that declares a Python runtime report
- **THEN** the command receives `ethos @ <wheel file URI>#sha256=<digest>` for the observer wheel
  derived from that runtime's wheel
- **AND** the retained attempt receipt names the supplied requirement

#### Scenario: The session child observes its own Ruff launch

- **WHEN** a session child runs `python -m ethos.domain.quality.nox run` with a Ruff argv after `--`
- **THEN** the operation returns Ruff's exit code and records that interpreter with the
  single launch
- **AND** the Nox parent environment needs no ETHOS installation

#### Scenario: A session child runs an older interpreter than the runtime

- **WHEN** the session child's interpreter is older than the runtime's interpreter line and within
  the observer's declared line
- **THEN** the observer wheel installs and the observer records that interpreter
- **AND** the same runtime wheel always derives the same observer wheel digest

#### Scenario: No exact wheel is available

- **WHEN** the invoking package is a source checkout
- **THEN** the attempt supplies no requirement
- **AND** a selected runtime whose package wheel is absent or changed refuses before launch
