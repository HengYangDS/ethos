## ADDED Requirements

### Requirement: A runtime payload mismatch names the paths that differ

When the files of a runtime image differ from its manifest, ETHOS SHALL refuse with
`hook_runtime_payload_mismatch` and SHALL name, in the refusal's observation, the runtime and the
paths found unexpected, missing or changed, each list sorted and at most 20 paths long beside its
full count. A difference made only of Python bytecode SHALL carry, as its next action, the deletion
of all bytecode below that runtime.

#### Scenario: A named runtime holds bytecode

- **WHEN** `ethos hook install` names a runtime whose image holds a `__pycache__` directory
- **THEN** the install blocks with `hook_install_failed:hook_runtime_payload_mismatch` and
  selects nothing
- **AND** its contract observation names the runtime and lists that directory as unexpected
- **AND** its next action names the deletion of all bytecode below that runtime.

#### Scenario: A file of a selected runtime has changed

- **WHEN** a file of a selected runtime's image no longer matches its manifest
- **THEN** the refusal's observation lists that file as changed
- **AND** the refusal carries no bytecode repair, even when the image also holds bytecode, which it
  lists as unexpected.
