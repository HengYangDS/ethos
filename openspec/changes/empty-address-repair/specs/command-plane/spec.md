## MODIFIED Requirements

### Requirement: Accepted signature repair command

ETHOS SHALL expose bounded repair of explicitly selected incorrect commit identity or signature,
the readiness of a rebuild of every declared ref's history with `--rebuild <record>`, and a keyless
`--census`; `--corrections` SHALL stay separate. Readiness is effect-free. Authorized
application SHALL preserve non-selected content, retain verifiable originals, re-sign affected
objects and apply exact selected refs. Historical evidence SHALL NOT be relabeled current.

#### Scenario: Exact selection and backup

- **WHEN** an operator requests signature or identity repair
- **THEN** readiness reports exact old identities, affected descendants and ref scope
- **AND** application requires unchanged coordinates and a verified recovery copy

#### Scenario: Only authorized bytes change

- **WHEN** signature or identity repair replaces commits
- **THEN** trees, messages, timestamps and unselected identities remain unchanged
- **AND** parent order follows the verified mapping with current repair signatures

#### Scenario: Stale or interrupted repair

- **WHEN** refs drift or an effect acknowledgement is lost
- **THEN** repair rejects stale state or observes durable results before retry
- **AND** no unrelated refs or worktrees are rewritten

#### Scenario: Re-entry after repair

- **WHEN** history that a signature or identity repair rewrote contains an officially archived
  Change
- **THEN** validated repair provenance preserves its exact intent bytes
- **AND** new proof, runtime binding and each peer publication are verified separately

#### Scenario: Continued history retains archived intent

- **WHEN** later commits descend from a completed repair or a sequence of completed repairs
- **THEN** archive resolution follows validated object mappings and native ancestry
- **AND** it preserves the original archive acceptance without requiring the current HEAD to be a
  repair result
- **AND** missing effect evidence or ambiguous replacement paths cannot supply archive authority

#### Scenario: Readiness has no signing effect

- **WHEN** an operator requests signature-repair readiness for an exact accepted head
- **THEN** ETHOS reports current prerequisites and the authorized apply action
- **AND** it does not create a replacement object or move refs or worktrees

#### Scenario: Application requires authorization

- **WHEN** repair application lacks explicit authorization or has stale coordinates
- **THEN** it rejects the request before creating a replacement object
- **AND** it identifies the failed boundary and one fresh next action

#### Scenario: Successful repair requires new proof

- **WHEN** the selected local repair effects finish and their postconditions hold
- **THEN** the result identifies the replacement commit and exact reproof command
- **AND** it does not claim proof, runtime activation or remote publication

#### Scenario: Recovery observes instead of repeating effects

- **WHEN** a signing or ref effect has completed but its acknowledgement was lost
- **THEN** recovery uses durable result evidence and current Git observations
- **AND** it does not create another replacement or repeat completed effects
- **AND** missing evidence remains unknown rather than implying completion

#### Scenario: Rebuild readiness reports by count

- **WHEN** an operator runs `ethos lane repair-signature --rebuild <record> --key-stdin`, without
  `--apply` or `--expect-head`
- **THEN** it selects `lane.repair-signature.rebuild.preview` and reports rebuild readiness by count
  and fixed gap name only
- **AND** it creates no object, record or side repository and moves no ref or worktree

#### Scenario: The census needs no record and no key

- **WHEN** an operator runs `ethos lane repair-signature --census`
- **THEN** it selects `lane.repair-signature.census`, which comes first, and reports counts by form
  and ref class, read-only
- **AND** `--rebuild`, `--key-stdin` or `--apply` beside `--census` refuses with
  `command_field_refused:<field>`

#### Scenario: A head is required only where an operation takes it

- **WHEN** a request omits `--expect-head`
- **THEN** rebuild readiness and the census run without it
- **AND** today's signature modes refuse the request

#### Scenario: Only rebuild readiness reads the key

- **WHEN** `--key-stdin` is given with `--census`
- **THEN** it refuses with `command_field_refused:key_stdin`

#### Scenario: A correction names an empty recorded address

- **WHEN** a correction's expected identity gives an empty email and a non-empty name
- **THEN** it selects only a commit whose recorded identity for that role has the same name and an
  empty email, and the repair writes the correction's replacement identity in its place
- **AND** against a commit whose recorded email is not empty, it refuses with
  `history_repair_expected_identity_mismatch` before creating a replacement object

#### Scenario: A replacement never writes an empty address

- **WHEN** a correction's replacement identity gives an empty name or an empty email
- **THEN** readiness refuses the correction with `history_repair_correction_invalid` before it
  reads any object

### Requirement: Git commit-message admission validates the final subject

The package runtime SHALL execute a `commit-msg` hook that reads the final
message file and compiles commit policy from the prospective index tree. It SHALL
validate the first message line against the commit grammar, and the whole message
above Git's scissors line against the paradigm's private-address pattern, before
Git creates the commit. It SHALL NOT claim that a not-yet-created object has a
valid signature.

#### Scenario: Raw Git commit has an invalid subject

- **WHEN** a repository with a valid commit policy invokes ordinary `git commit`
  with a non-conforming final subject
- **THEN** the installed `commit-msg` transport rejects object creation with
  `commit_subject_invalid`
- **AND** it uses no parser or grammar other than the existing `CommitPolicy`.

#### Scenario: The staged policy changes in the same commit

- **WHEN** `.ethos/workspace.toml` is added, changed, or removed in the index
- **THEN** `commit-msg` evaluates the exact policy represented by that index
- **AND** unstaged working-tree bytes do not govern the prospective commit.

#### Scenario: Local commit-message transport is bypassed

- **WHEN** a commit is created with `git commit --no-verify`
- **THEN** no local pre-object claim is made
- **AND** pre-push and hosted commit-range admission still validate the created
  object through the same policy owner.

#### Scenario: A verbose commit removes a private address

- **WHEN** `git commit --verbose` places a staged diff that removes a
  private-class address below the scissors line
- **THEN** `commit-msg` admits a message whose text above that line names no such
  address.

#### Scenario: Raw Git commit has an empty address

- **WHEN** ordinary `git commit` runs in a governed repository whose effective author or committer
  email is empty, whether or not the commit policy constrains that role
- **THEN** the installed `commit-msg` transport rejects object creation with
  `commit_author_identity_unavailable` or `commit_committer_identity_unavailable`.

### Requirement: Lifecycle commit objects carry the paradigm's SSH signature

ETHOS SHALL create direct lifecycle commit objects through one owner that
compiles the repository commit policy, the paradigm's subject grammar and SSH
signature with the optional tracked `[commit_policy]` declaration from
`.ethos/workspace.toml`, validates the explicit commit subject, projects the
signing configuration into Git execution, and verifies the resulting object
before a ref, Lease, or worktree effect.

#### Scenario: Signing is enabled and trusted

- **GIVEN** a governed repository, with or without a tracked commit policy
- **WHEN** a lifecycle operation creates a commit object
- **THEN** the Git invocation requires an SSH signature even when ambient or local `commit.gpgsign`
  is absent or false
- **AND** external trust verification passes before any repository effect.

#### Scenario: A repository declares no commit policy

- **WHEN** a repository has no `[commit_policy]` declaration
- **THEN** ETHOS applies the paradigm's subject grammar and SSH signature
- **AND** mutable Git configuration does not become an implicit ETHOS policy.

#### Scenario: Tracked commit policy is malformed

- **WHEN** a present commit-policy table has an unknown field, invalid type, or invalid subject
  expression
- **THEN** the lifecycle operation reports the exact policy gap before invoking a mutating Git
  command
- **AND** it does not fall back to ambient Git policy.

#### Scenario: Generated subject is not admitted

- **WHEN** an ETHOS lifecycle operation proposes or receives a subject that the compiled grammar
  does not admit
- **THEN** the operation blocks before object creation and exposes one explicit subject input as its
  continuation
- **AND** ETHOS does not emit a hard-coded universal replacement subject.

#### Scenario: Required signature is not trusted

- **WHEN** object creation, signing, or external trust verification fails
- **THEN** the lifecycle operation reports the typed signing gap with the Git execution diagnostics
- **AND** no ref, Lease, or worktree effect remains.

#### Scenario: The effective address is empty

- **WHEN** a lifecycle operation would create a commit object whose effective author or committer
  email is empty, whether or not the commit policy constrains that role
- **THEN** it refuses with `commit_author_identity_unavailable` or
  `commit_committer_identity_unavailable` before Git creates the object
- **AND** no ref, Lease, or worktree effect remains.
