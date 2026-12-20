## ADDED Requirements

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
