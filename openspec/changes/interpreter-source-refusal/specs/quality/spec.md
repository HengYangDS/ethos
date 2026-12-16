## ADDED Requirements

### Requirement: A non-copyable proof interpreter is refused before the slot wait

The full proof SHALL check, in its readiness tier and before it waits for its proof slot or host
load, that the interpreter its package gates will run under can serve as the install smoke's
relocatable image source, and SHALL refuse with the same gaps the install smoke would raise. A plan
whose gates need no such interpreter SHALL NOT be refused for it.

#### Scenario: A proof under a framework build is refused in its readiness tier

- **WHEN** a full proof runs in a checkout whose environment is based on a macOS framework build
- **THEN** the readiness tier refuses with `hook_runtime_interpreter_source_unavailable` and
  `hook_runtime_interpreter_framework_build`
- **AND** the proof does not wait for its slot or host load, and runs none of its package gates

#### Scenario: A copyable interpreter passes the check

- **WHEN** a full proof runs in a checkout whose environment is based on an interpreter that the
  install smoke admits
- **THEN** the readiness check passes and the proof continues to its slot wait

#### Scenario: An operator learns it from the readiness tier alone

- **WHEN** an operator runs `ethos prove --readiness --execute` in a checkout whose environment
  is based on a framework build
- **THEN** the result does not pass and names the same two gaps

### Requirement: An interpreter-source refusal names its cause

A refusal of a Python image source SHALL carry `hook_runtime_interpreter_source_unavailable` first
and, beside it, the cause read for the interpreter that was checked: a framework build, an identity
that differs from the interpreter that runs the check, or a layout that cannot be copied. Each cause
SHALL be a registered code whose repair names what to rebuild the environment on.

#### Scenario: A framework build names itself

- **WHEN** the image source is checked for an environment based on a macOS framework build and no
  other installed interpreter is admitted
- **THEN** the refusal carries `hook_runtime_interpreter_source_unavailable` followed by
  `hook_runtime_interpreter_framework_build`

#### Scenario: A mismatched identity names itself

- **WHEN** the only installed candidate has a different version, ABI, implementation or
  architecture from the interpreter that runs the check
- **THEN** the refusal carries `hook_runtime_interpreter_identity_mismatch`

#### Scenario: A layout that cannot be copied names itself

- **WHEN** a candidate is a direct, congruent interpreter whose library tree links outside itself
- **THEN** the refusal carries `hook_runtime_interpreter_layout_not_copyable`
