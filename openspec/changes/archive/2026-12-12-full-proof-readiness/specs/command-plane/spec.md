## ADDED Requirements

### Requirement: An executed full proof refuses generated residue before its gates

When a planned gate runs the generated-artifacts provider and its policy refuses the root, an
executed full proof SHALL refuse with the policy's own required gaps before its first gate. A full
proof's preview SHALL report those gaps in a note and SHALL NOT add them to its required gaps.

#### Scenario: Residue at the root of an executed proof

- **WHEN** a full proof is executed on a root that holds a generated cache directory the policy
  denies, and a planned gate runs the generated-artifacts provider
- **THEN** the proof is `gapped` with the policy's gaps for that directory
- **AND** no gate ran

#### Scenario: Residue at the root of a preview

- **WHEN** a full proof is previewed on the same root
- **THEN** its required gaps equal those of the same preview on a root without the directory
- **AND** its result holds a note that names the policy's gaps
- **AND** its next action names their removal

#### Scenario: A clean root

- **WHEN** a full proof starts on a root that the generated-artifacts policy accepts
- **THEN** its result holds no gap and no note from this reading

#### Scenario: No planned gate runs the policy

- **WHEN** no planned gate of a full proof runs the generated-artifacts provider
- **THEN** the policy is not applied at the proof's start

### Requirement: A full proof notes a Lease that ends inside it

A full proof, previewed or executed, SHALL report a note when the root is a work lane whose valid
Lease ends before the admission bound plus the longest deadline among its planned gates has passed
from the proof's start. The note SHALL NOT change the proof's verdict, state or required gaps. A
preview whose only gap is that it was not executed SHALL name the Lease renewal as its next action
while the note is present and no residue note is.

#### Scenario: The Lease ends inside the horizon

- **WHEN** a full proof is previewed in a work lane whose valid Lease ends before the horizon
- **THEN** its result holds a note that names the Lease's end and the horizon
- **AND** its next action is `ethos lane lease renew` for that root
- **AND** its verdict, state and required gaps equal those of the same preview with a Lease that
  ends after the horizon

#### Scenario: No Lease is required

- **WHEN** a full proof starts in a root that needs no Lease
- **THEN** its result holds no Lease note

### Requirement: A full proof notes a complete Change that is not archived

A full proof, previewed or executed, SHALL report a note when its bound Change has at least one task,
every task done, and is not archived. The note SHALL NOT change the proof's verdict, state or
required gaps. A preview whose only gap is that it was not executed SHALL name the archive of that
Change as its next action while the note is present and no residue or Lease note is.

#### Scenario: A complete Change that is not archived

- **WHEN** a full proof is previewed while its bound Change has tasks, none remaining, and the Lease
  ends after the horizon
- **THEN** its result holds a note that names the Change
- **AND** its next action is the preview of `ethos lane archive-change` bound to that Change and the
  current head

#### Scenario: An executed proof keeps its next action

- **WHEN** a full proof is executed while its bound Change has tasks and none remaining
- **THEN** its result holds the archive note
- **AND** its next action is the one it names without the note

#### Scenario: A Change with open tasks or none

- **WHEN** a full proof starts while its bound Change has a remaining task, or has no task
- **THEN** its result holds no archive note
