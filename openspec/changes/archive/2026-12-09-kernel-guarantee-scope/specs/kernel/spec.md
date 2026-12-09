## ADDED Requirements

### Requirement: Kernel refusals name the invariants they guard

The gap registry row of a code that refuses an effect to keep a kernel invariant SHALL name the
title of each accepted requirement whose invariant the code guards. A test SHALL refuse a named
title that no accepted requirement carries, and a guarding code that no test file names. A test file
that names a code is a floor; it does not show that a test observes the refusal.

#### Scenario: A guarded title that no requirement carries is refused

- **WHEN** a registry row names, as a requirement its code guards, a title that no accepted
  specification carries
- **THEN** the registry test fails and names the code and the title

#### Scenario: A guarding code that no test names is refused

- **WHEN** a registry row names a requirement that its code guards, and no test file names the code
- **THEN** the registry test fails and names the code
