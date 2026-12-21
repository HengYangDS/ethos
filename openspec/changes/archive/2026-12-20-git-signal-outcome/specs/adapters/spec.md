## ADDED Requirements

### Requirement: A Git process ended by a signal is no answer

The Git adapter SHALL answer only from a Git process that ran to its end. An invocation whose
Git ends by a signal, a negative return code, SHALL raise `git_process_signaled` with verdict
unknown, checked or not, and SHALL NOT hand the caller a status it can read as an answer. A
positive exit status SHALL keep the result it has today.

#### Scenario: A signalled unchecked call raises instead of returning a status

- **WHEN** a Git invocation with `check=False` ends with a negative return code
- **THEN** the call raises `git_process_signaled` with verdict unknown and returns no completed
  result

#### Scenario: A signalled checked call raises the Git failure

- **WHEN** a Git invocation with `check=True` ends with a negative return code
- **THEN** the call raises `git_process_signaled` with verdict unknown instead of the native
  called-process error

#### Scenario: A positive exit status remains an answer

- **WHEN** a Git invocation ends with exit status 1 or 128
- **THEN** an unchecked call returns that completed result and a checked call raises the native
  called-process error, as before

#### Scenario: A network Git call follows the same rule

- **WHEN** a network Git invocation ends with a negative return code
- **THEN** it raises `git_process_signaled` with verdict unknown
