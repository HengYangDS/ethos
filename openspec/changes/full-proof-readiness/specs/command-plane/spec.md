## ADDED Requirements

### Requirement: A full proof refuses generated residue before its gates

A full proof, previewed or executed, SHALL apply the generated-artifacts policy to the root before
its first gate and before it asks for admission whenever one of its planned gates declares that
policy's provider. When the policy refuses the tree, the proof SHALL refuse with the policy's own
required gaps and SHALL run no gate. A tree that the policy accepts SHALL receive no gap from this
reading.

#### Scenario: Residue at the root

- **WHEN** a full proof is executed on a root that holds a generated cache directory the policy
  denies, and a planned gate declares the generated-artifacts provider
- **THEN** the proof is `gapped` with the policy's gaps for that directory
- **AND** no gate ran and no admission was asked for

#### Scenario: A clean root

- **WHEN** a full proof starts on a root that the generated-artifacts policy accepts
- **THEN** its result holds no gap from this reading

#### Scenario: No planned gate reads the policy

- **WHEN** no planned gate of a full proof declares the generated-artifacts provider
- **THEN** the policy is not applied at the proof's start

### Requirement: A full proof notes a Lease that ends inside it

A full proof, previewed or executed, SHALL report a note when the root is a work lane whose valid
Lease ends before the admission bound plus the longest deadline among its planned gates has passed
from the proof's start. The note SHALL NOT change the proof's verdict, state or required gaps. A
preview whose only gap is that it was not executed SHALL name the Lease renewal as its next action
while the note is present.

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

A full proof, previewed or executed, SHALL report a note when its bound Change has every task done
and is not archived. The note SHALL NOT change the proof's verdict, state or required gaps. A
preview whose only gap is that it was not executed SHALL name the archive of that Change as its
next action while the note is present and no Lease note is.

#### Scenario: A complete Change that is not archived

- **WHEN** a full proof is previewed while its bound Change has no remaining task and the Lease
  ends after the horizon
- **THEN** its result holds a note that names the Change
- **AND** its next action is `ethos lane archive-change` bound to that Change and the current head

#### Scenario: An executed proof keeps its next action

- **WHEN** a full proof is executed while its bound Change has no remaining task
- **THEN** its result holds the archive note
- **AND** its next action is the one it names without the note

#### Scenario: A Change with open tasks

- **WHEN** a full proof starts while its bound Change has a remaining task
- **THEN** its result holds no archive note
