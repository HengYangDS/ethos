# repository-governance

## MODIFIED Requirements

### Requirement: Agent Invocation Admission Boundary

ETHOS SHALL evaluate mutation-capable invocation as an action-specific request
over applicable Commitments, current repository facts, and bounded Evidence.
Authority SHALL rank truth sources rather than act as an identity or permission
engine. Intent and confirmation flags, holder labels, identity assertions, and
prior decisions SHALL NOT become reusable authorization by themselves.

#### Scenario: mutation decision is exact-request bound

- **WHEN** ETHOS evaluates a mutation request
- **THEN** it returns `pass`, `block`, or `unknown` with `why`, `next_action`,
  and `required_gaps`
- **AND** the decision binds action, resource, expected mutable state, policy
  refs, evidence refs, and decision basis
- **AND** a `pass` applies only to that request and mints no role, capability,
  session, token, or reusable authorization.

#### Scenario: confirmation and user instruction do not bypass policy

- **WHEN** a caller supplies `--apply`, `--authorize`, another destructive
  confirmation, or an unverified session instruction
- **THEN** ETHOS treats it as execution intent or active-session reasoning input
- **AND** it is not caller authentication or durable repository policy
- **AND** any resulting waiver, exception, or policy change still becomes a
  bounded Commitment/Change and passes applicable mutation and transition
  controls.

#### Scenario: external identity remains bounded Evidence

- **WHEN** a Commitment requires organization or workload identity
- **THEN** an adapter verifies the minimum issuer-qualified identity reference,
  audience, method, validity, optional delegation, and attestation digest
- **AND** admission separately checks whether that attestation is sufficient for
  the exact action
- **AND** credentials, bearer tokens, unnecessary personal attributes, and a
  Principal, Agent, Session, Team, Party, or account registry remain outside
  repository truth.

#### Scenario: a supplied holder label is not the holder

- **GIVEN** a valid current Lease names one holder and generation
- **WHEN** a different process presents that holder's label and attempts a lane
  write
- **THEN** ETHOS blocks the write and names the mismatch and the exact transfer
  or takeover that would make the caller the holder
- **AND** a lane write requires the calling process itself to hold the Lease,
  not a label it presents
- **AND** the Lease generation, worktree and index remain unchanged
- **AND** the label that was presented is reported as unverified, not as
  authentication.

#### Scenario: governance controls cannot approve themselves

- **GIVEN** a Change modifies authorization policy, identity trust, proof floors,
  admission code, owner scripts, schemas, or enforcement adapters
- **WHEN** ETHOS evaluates promotion
- **THEN** accepted incumbent controls run from incumbent or protected external
  provenance and candidate controls separately prove candidate conformance
- **AND** the decision binds both heads, control digests, and runner provenance
- **AND** unavailable incumbent provenance defers rather than trusts candidate
  controls
- **AND** first policy adoption requires a bootstrap approver/verifier configured
  outside the candidate tree and a bootstrap decision Attestation.

### Requirement: Lease generation identity is complete across boundaries

Every status, handoff, retirement, receipt and effect SHALL bind a Lease by
exactly lane ref, holder identity, positive generation and expiry; the holder
identity is one the holding process itself can present, recorded at mint.
Incomplete or stale bindings SHALL fail. Lease SHALL NOT store any further ID,
fingerprint, Git coordinate, Commitment or workflow field. Git HEAD/tree,
package identity and effect evidence SHALL remain bound by native facts, content
identities and Attestations.

#### Scenario: A boundary omits or changes a Lease fact

- **WHEN** an otherwise matching Lease binding omits or changes lane ref, holder
  identity, generation, or expiry
- **THEN** ETHOS rejects the handoff, retirement, or mutation effect
- **AND** the current Lease and Git carriers remain unchanged.

#### Scenario: A caller declares another generation's holder label

- **WHEN** a process under another session of a declared agent runtime presents
  a holder label equal to the current Lease's holder
- **THEN** ETHOS reports the holder mismatch, admits nothing, and names the
  transfer or takeover that would make the caller the holder
- **AND** a Lease minted before the holder identity was recorded reports the
  missing identity and admits nothing until its holder rebinds or a takeover
  mints a new generation
- **AND** a rebind is admitted only to the session that the Lease's holder label
  names exactly
- **AND** a recorded holder identity that cannot be read names no session, so
  the Lease stays readable and its holder rebinds it.

#### Scenario: A caller without a derived identity presents the holder label

- **WHEN** a process whose lineage carries no declared agent runtime, or whose
  nearest agent runtime declares no session marker, presents the current
  Lease's holder label
- **THEN** ETHOS decides on that label alone and reports a declared or
  unavailable identity basis for the decision
- **AND** it does not claim that the caller was observed as the holder.

#### Scenario: The process table cannot be read

- **WHEN** a caller presents the holder label of a Lease that records a holder
  identity, and the platform's process table, an entry on the way to the
  caller's nearest agent runtime, or that runtime's environment cannot be read
- **THEN** ETHOS refuses the write and reports that the caller's identity is
  unavailable
- **AND** a Lease that records no holder identity is still decided on its label.

#### Scenario: Unavailable-holder recovery is admitted

- **WHEN** an accepted takeover authorization admits replacing one complete
  foreign Lease generation
- **THEN** ETHOS applies the same exact-generation transfer used by ordinary
  holder transfer
- **AND** no unavailable-holder wrapper or parallel destructive effect exists.

#### Scenario: Cross-host destination import is acknowledged

- **WHEN** the package target actor imports one verified handoff package
- **THEN** ETHOS creates one destination-local Lease generation
- **AND** its content-addressed acknowledgement binds the package identity and
  exact source Git facts separately from the destination lane ref, holder ref,
  generation, and expiry
- **AND** edited, incomplete, or non-target acknowledgements cannot authorize
  source revocation.

#### Scenario: Cross-host import fails after Lease acquisition

- **WHEN** destination restoration fails after the new Lease is acquired
- **THEN** ETHOS removes only the exact created Git carriers
- **AND** revokes only that exact Lease generation after carrier absence is
  proven
- **AND** uncertain compensation retains observable state and fails closed.

#### Scenario: The same content-addressed package is exported again

- **WHEN** the derived package directory already exists
- **THEN** ETHOS verifies and reuses the identical immutable package
- **AND** it never recursively deletes or replaces existing package content.

### Requirement: Repository Transition Decision Basis

ETHOS SHALL report enforcement boundary, identity basis, mutable-state bindings,
evidence boundary, verifier provenance, and time basis as orthogonal decision
facts rather than a scalar trust score. Strong claims SHALL be limited to the
truth horizon and enforcement coverage actually proved. The identity basis SHALL
state whether the caller's identity was derived from the calling process or
declared by it.

#### Scenario: local guards do not masquerade as hosted enforcement

- **WHEN** prewrite, local hooks, and current lease checks admit local work
- **THEN** the decision reports local-process enforcement and its exact state,
  identity, evidence, verifier, and time bases
- **AND** it reports a derived identity basis where the calling process was
  observed, and a declared basis where only a caller-supplied label exists
- **AND** it does not claim hosted verification, adversarial isolation, or that a
  same-user bypass was impossible.

#### Scenario: prevention claim requires complete mediation

- **WHEN** ETHOS claims that a truth-horizon ref transition could not bypass
  admission
- **THEN** an enforcement receipt proves that the boundary mediated every
  relevant transition at that horizon
- **AND** a hook, CI file, or provider template alone proves configuration intent
  rather than live enforcement
- **AND** unknown or bypassable coverage makes no prevention claim.

#### Scenario: local accepted and remote publication remain distinct

- **WHEN** independent clones integrate or publish concurrent work
- **THEN** local candidate/accepted transitions bind state within their own Git
  common directory
- **AND** the remote old/new ref update is the shared cross-host publication
  horizon
- **AND** stale conflicts fail by expected-state comparison
- **AND** local readiness is not reported as remote publication or hosted proof.

#### Scenario: decision dimensions do not substitute for one another

- **WHEN** an action requires identity, state, freshness, verifier, or evidence
  obligations
- **THEN** every required dimension is independently satisfied
- **AND** strong identity does not repair stale proof, HEAD-bound proof does not
  identify a caller, and local time does not upgrade hosted evidence
- **AND** malformed or unverifiable time fails closed where freshness is required.
