## ADDED Requirements

### Requirement: Repeated identical read-only Git queries share one execution per invocation

Within one CLI invocation, a Git read-only query that repeats an earlier query's exact
repository, arguments and environment SHALL observe the earlier result without starting a
second process, until an effect intervenes. An effectful Git command, or any command not on the
adapter's declared read-only list, SHALL end the sharing so that a following query executes and
observes the effect. No result SHALL survive its invocation.

#### Scenario: The same read twice starts one process

- **WHEN** one invocation asks the same read-only query twice with no effect between the two
- **THEN** the repository records one child process for that query and both answers are equal

#### Scenario: A read after an effect re-executes

- **WHEN** an effectful Git command runs between two identical read-only queries in one
  invocation
- **THEN** the second query starts a process anew and observes the effect

#### Scenario: A command outside the declared list ends the sharing

- **WHEN** a Git command that the adapter does not declare read-only runs
- **THEN** a following identical read-only query executes instead of reusing an earlier result

#### Scenario: The next invocation starts empty

- **WHEN** one invocation ends and the next asks the same read-only query
- **THEN** the new invocation starts a process and observes the repository as it is then
