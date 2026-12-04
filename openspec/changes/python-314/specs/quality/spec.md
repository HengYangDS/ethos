## MODIFIED Requirements

### Requirement: Hosted host conformance runs in declared tiers

Hosted CI SHALL run host conformance in declared tiers. The declared legs are Linux x64 and macOS
arm64 at the one supported Python version, and every event SHALL run both: a push, a pull request, a
batch-head dispatch that names the head it qualifies and a drift schedule. With one supported Python
version the full matrix and the push tier coincide, so no fuller tier exists to withhold from a
push. A dispatch whose named head differs from its commit SHALL fail.

#### Scenario: A push runs the push tier

- **WHEN** `dev` or a proposal ref is pushed to GitHub
- **THEN** host conformance runs on Linux x64 and macOS arm64 at Python 3.14
- **AND** no other host conformance leg exists to run

#### Scenario: A batch head is qualified on GitHub

- **WHEN** a dispatch names the head it qualifies and runs at that commit
- **THEN** host conformance runs the same legs as a push

#### Scenario: A dispatch names a stale head

- **WHEN** a dispatch names a head that differs from the commit it runs at
- **THEN** no commit-scoped job runs
- **AND** the aggregate check fails

### Requirement: One aggregate check reports the per-push jobs

GitHub's projection SHALL carry one aggregate job, `hosted checks`, that needs every required job of
a commit run, commit-range admission and the required suite legs included, and runs whatever their
results. It SHALL pass only when each needed job succeeded where its event runs it and was skipped
only where its event has no such job. It SHALL NOT need a job that may fail: the external link
observation. Its result is a host observation, not repository proof.

#### Scenario: A per-push job fails

- **WHEN** commit-range admission, a host conformance leg or the quality gates job fails or is
  cancelled
- **THEN** `hosted checks` fails

#### Scenario: A job is skipped on a commit run

- **WHEN** a push of `dev` or a proposal ref, or a pull request, ends with commit-range admission,
  host conformance or the quality gates job skipped
- **THEN** `hosted checks` fails

#### Scenario: An event has no such job

- **WHEN** `main` follows `dev` and its admission succeeds, or a batch-head dispatch or the drift
  schedule ends with every commit-scoped job successful
- **THEN** `hosted checks` succeeds with the jobs that the event does not have skipped

#### Scenario: A push has no suite leg

- **WHEN** a push or a pull request ends with its per-push jobs successful and the suite legs
  skipped
- **THEN** `hosted checks` succeeds

#### Scenario: A required suite leg fails

- **WHEN** a batch-head dispatch or the drift schedule ends with the Linux x64 leg at Python 3.14
  failed, cancelled or skipped
- **THEN** `hosted checks` fails

#### Scenario: The external link observation fails

- **WHEN** external link health finds an unreachable or redirecting link while every required
  per-push job succeeds
- **THEN** its job keeps its report and fails by its declared tolerance without failing the run
- **AND** `hosted checks`, which neither needs that job nor reads its result, succeeds

### Requirement: Suite legs repeat the test suite once for a release

A batch-head dispatch and the drift schedule SHALL repeat the Python test suite, through the shipped
behavior probe and within the test gate's deadline, on Linux x64 at Python 3.14. With the quality
gates job on Linux arm64 and the local proof on macOS arm64, each operating system and both
architectures run the suite once for a release on the one supported interpreter. Every suite leg
SHALL be required.

#### Scenario: A batch head is qualified

- **WHEN** a dispatch names the head it qualifies and runs at that commit
- **THEN** the suite runs on Linux x64 at Python 3.14
- **AND** each leg runs the tests on the interpreter of its own Python version
- **AND** each leg uploads its JUnit and coverage reports whether its tests pass or fail

#### Scenario: A push or pull request runs no suite leg

- **WHEN** `dev` or a proposal ref is pushed, or a pull request is opened or updated
- **THEN** no suite leg runs

#### Scenario: The test gate's deadline bounds a leg

- **WHEN** a suite leg is projected
- **THEN** it passes the timeout that the test gate declares to the probe as the suite's deadline
- **AND** the leg's environment sync and its suite share that one deadline
- **AND** a suite job class whose timeout does not exceed that timeout by the declared margin for
  the leg's supply steps does not compile
