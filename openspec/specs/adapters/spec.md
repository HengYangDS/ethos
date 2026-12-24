# ETHOS Adapters

## Purpose

ETHOS SHALL connect repository lifecycle semantics to provider-specific Git,
SQLite, process, package-manager, hosted CI, and protocol runtimes without
treating any provider as product truth.

## Requirements

### Requirement: Exact-request Mutation Admission

Only a `pass` verdict may authorize an effect; `block` and `unknown` both fail closed.

ETHOS SHALL block apply-mode land and publish unless execution confirmation, expected HEAD binding,
applicable Commitments, current facts, and required Evidence admit the exact request. Confirmation
SHALL NOT authenticate a caller or create reusable authorization.

#### Scenario: Apply mode is requested

- **WHEN** `ethos land --apply` or `ethos publish --receipt <path> --apply` runs
- **THEN** ETHOS requires explicit confirmation and expected HEAD before any mutation can proceed
- **AND** the decision binds action, resource, expected state, policy refs, evidence refs, and
  decision basis
- **AND** it mints no role, token, session, or reusable permission.

### Requirement: Work Lane Topology

ETHOS SHALL classify linked worktrees by local repository role and SHALL keep remote review refs
outside local authoring authority. ETHOS SHALL report each worktree from one whole Git record, so
its path, head, branch or detached state, lock and prune state, and their reasons are exactly the
values Git records, even when one of them holds a newline.

#### Scenario: Role policy is projected

- **WHEN** `ethos status --json` or `ethos lane status --json` reports workspace topology
- **THEN** local role order is `release_root -> accepted_root -> candidate -> work_lane`
- **AND** a configured `proposal/*` target is classified only by publication admission as
  `proposal_ref`
- **AND** no proposal ref grants local authoring or Lease authority.

#### Scenario: Foreign Work Lanes exist

- **WHEN** `ethos status` or `ethos lane status` inspects a repository with a
  linked `work/*` lane outside the current checkout
- **THEN** ETHOS reports the foreign lane path, branch, head, and role from Git
  worktree metadata
- **AND** ETHOS reports `foreign_work_lane_present` as a coordination signal
- **AND** ETHOS does not read, modify, close, or clean the foreign lane
- **AND** ETHOS reports a non-authoritative action preview with observe as the
  only candidate action and write, land, and retire blocked
- **AND** actual mutation re-evaluates its exact current request.

#### Scenario: Worktree records are reported whole

- **WHEN** `ethos lane status --json` reports workspace topology while a worktree's path or lock
  reason holds a newline, or a worktree is locked or prunable
- **THEN** each `data.worktrees` entry comes from one Git record and reports its exact `path`, its
  `head` and its `branch`, which is `detached` when Git records no branch
- **AND** `locked` and `prunable` are `true` or `false`, and `lock_reason` and `prune_reason` hold
  the reason as Git records it, unquoted, or the empty string
- **AND** no worktree is split into another record or merged with one.

### Requirement: Prewrite Admission

ETHOS SHALL admit tracked authoring only from an owned `work/*` lane.

#### Scenario: Protected root write is requested

- **WHEN** `ethos lane prewrite` checks tracked candidate paths from an accepted
  root, candidate, detached checkout, or other non-Work-Lane checkout
- **THEN** ETHOS blocks the request with `protected_lane_prewrite_blocked`.

#### Scenario: Owned Work Lane write is requested

- **WHEN** `ethos lane prewrite` checks tracked candidate paths from a `work/*`
  lane whose editor root matches the checkout root
- **THEN** ETHOS admits the write and returns a structured admission report.

#### Scenario: Work Lane write lacks editor-root binding

- **WHEN** `ethos lane prewrite` checks tracked candidate paths from a `work/*`
  lane without editor-root binding
- **THEN** ETHOS blocks the request with `editor_root_missing`.

#### Scenario: Proposal ref is checked out locally

- **WHEN** `ethos lane prewrite` evaluates tracked mutation from a `proposal/*` checkout
- **THEN** the checkout has no authoring role
- **AND** ETHOS blocks the write rather than suggesting that the proposal ref is a Work Lane.

### Requirement: Lease-backed Lane Start

ETHOS SHALL create a Work Lane from the exact candidate object by default, or from an
explicitly selected full trusted commit OID, under current repository identity, commit
policy, trust and runtime authority. It SHALL acquire one Git-common Lease generation and
require official OpenSpec intent before tracked authoring; raw Git worktree creation lacks
the Lease relation and is not governed Work Lane state. An explicit base SHALL NOT rewrite
candidate, accepted, release or another lane.

#### Scenario: Work Lane start is applied

- **WHEN** the public command creates a lane from a clean accepted repository
- **THEN** it creates the exact worktree/ref and one Git-common Lease generation
- **AND** it creates no tracked Commitment carrier, Claim boundary, or mirrored Git coordinates

#### Scenario: Existing Change continuation is applied

- **WHEN** work continues in an already owned clean Work Lane
- **THEN** ETHOS retains the same lane and Lease relation and re-observes current Git and OpenSpec facts
- **AND** it copies no intent carrier or repository coordinates

#### Scenario: Work Lane start intent is absent or ambiguous

- **WHEN** a new Work Lane has no active official OpenSpec Change
- **THEN** lane creation remains complete
- **AND** tracked product authoring remains blocked until exactly one official Change exists

#### Scenario: Work Lane start is requested from a non-accepted or dirty root

- **WHEN** lane start runs from an existing Work Lane or dirty accepted root
- **THEN** ETHOS blocks before mutation

#### Scenario: An explicit immutable base is selected

- **WHEN** the caller selects a full trusted commit OID different from the current candidate
- **THEN** preview, apply and recovery retain that exact base
- **AND** the native effect creates only the selected lane ref while asserting the observed candidate
- **AND** the native birth reader derives the lane boundary from that same validated effect
- **AND** the current runtime, candidate ref, foreign indexes and leases remain unchanged

#### Scenario: Explicit base trust or identity is invalid

- **WHEN** the base is absent, abbreviated, unsigned, untrusted or violates current explicit attribution
- **THEN** no lane ref, worktree or Lease is created
- **AND** apply rechecks current trust after preparation, without consuming the base's historical policy

#### Scenario: Historical lane startup fails after creation

- **WHEN** native startup fails after this invocation creates owned resources
- **THEN** compensation removes only those exact created resources
- **AND** it retains the original base in recovery and preserves candidate and foreign work

### Requirement: Admission Before Product Audit

ETHOS SHALL evaluate apply-mode mutation admission before running product repository-audit checks.

#### Scenario: Apply mode is blocked by lane admission

- **WHEN** `ethos land --apply` is invoked from a protected root with explicit authorization and
  expected HEAD
- **THEN** ETHOS returns structured `blocked` JSON with `protected_root_mutation`
- **AND** ETHOS does not require the target repository to contain ETHOS product repository
  governance schemas before reporting the admission failure

### Requirement: Evidence Locality

ETHOS SHALL keep local runtime state separate from durable evidence.

#### Scenario: Evidence is emitted

- **WHEN** ETHOS creates proof evidence
- **THEN** the evidence is HEAD-bound, digest-addressed, and separate from
  ignored local runtime state

### Requirement: Bounded External Evidence Adapters

External identity, hosted-enforcement, and control-replacement evidence SHALL be
validated only when the selected Commitment requires its exact Attestation
predicate and bindings. An external adapter stores no credentials and mints no
authority.

#### Scenario: control replacement uses protected bootstrap evidence

- **WHEN** a candidate changes admission, proof, schema, hook, identity, or
  enforcement controls
- **THEN** closeout requires candidate-external proof and decision Attestations
  binding both heads, control digests, verifier digest, proof digest, and
  decision identity
- **AND** a hand-authored summary or historical Chronicle cannot satisfy it

#### Scenario: Control removal and branch-role changes cannot evade admission

- **WHEN** a candidate deletes, renames, or changes a declared control
- **THEN** closeout requires the same exact Attestation query
- **AND** an unavailable diff blocks rather than returning pass

#### Scenario: hosted prevention requires exact receipt

- **WHEN** ETHOS claims hosted prevention
- **THEN** a provider receipt Attestation binds remote, commit, tree, action,
  proof and policy digests, verifier, issuer, validity, and signature
- **AND** local hooks or provider configuration alone do not prove prevention

#### Scenario: independent re-execution requires an exact signed receipt

- **WHEN** ETHOS projects independent re-execution
- **THEN** the exact signed receipt Attestation binds the same hosted facts
- **AND** local re-execution alone does not satisfy the hosted predicate

#### Scenario: provider-local reference implementation is physically bounded

- **WHEN** an operator enables external verification
- **THEN** its executable remains outside ETHOS product source and distribution
- **AND** it consumes the provider-neutral Attestation contract

#### Scenario: Generic Git server enforcement is disabled by default

- **WHEN** no provider-local adapter is enabled
- **THEN** ordinary local governance requires no account, key, daemon, or store
- **AND** no missing provider adapter mints or removes authority

#### Scenario: A protected generic Git update has an exact independent receipt

- **WHEN** an enabled adapter receives a protected update
- **THEN** it admits only an exact valid signed provider receipt Attestation
- **AND** malformed, stale, failed, unsigned, or mismatched evidence blocks

#### Scenario: An update is outside the configured protected set

- **WHEN** a provider adapter receives an update outside its protected set
- **THEN** it does not require the hosted predicate for that ref
- **AND** it does not infer policy from the proposed tree

#### Scenario: The server adapter remains a thin physical extension

- **WHEN** any Forge or generic Git provider projects enforcement
- **THEN** it conforms to the same Attestation query
- **AND** it does not become a second governance kernel

### Requirement: Cross-host Handoff Adapter

ETHOS SHALL transfer content-addressed Git and context artifacts, never the
source SQLite lease. Preserved tracked and non-ignored untracked work SHALL be
restored before the destination lease is acknowledged, and partial imports
SHALL roll back branch and worktree residue.

#### Scenario: preserved handoff is imported safely

- **WHEN** a verified preserved handoff package is imported into a clean
  accepted-root clone
- **THEN** ETHOS creates a destination-local branch, worktree, and Lease
  generation
- **AND** restores tracked and non-ignored untracked content before acknowledgement
- **AND** rolls back branch and worktree state if restoration or lease creation fails.

### Requirement: Internal ETHOS Gate Fast Path

ETHOS SHALL execute gates that declare Python `providers` in-process and gates
that declare a `command` through the subprocess adapter.

#### Scenario: Internal gate runs without nested CLI process

- **WHEN** the local runner executes a gate that declares `providers`
- **THEN** ETHOS calls each declared provider in-process without a nested CLI
  process
- **AND** a gate that declares a `command` still uses the subprocess adapter

### Requirement: Official OpenSpec Lifecycle Adapter

The official OpenSpec CLI SHALL own validation and archival for the selected
OpenSpec profile. ETHOS SHALL consume its native observations and distinguish
source acceptance from whole-Change completion. An active Change SHALL remain
the sole tracked intent and progress carrier during integration and delivery.

#### Scenario: official active state is malformed or ambiguous

- **WHEN** official `list --json` has an invalid shape, an absent requested Change
  or several implicitly selectable Changes
- **THEN** ETHOS blocks with the precise missing or ambiguous fact
- **AND** it does not select by timestamp, directory order or a private task parser.

#### Scenario: source is ready while delivery tasks remain

- **WHEN** one valid active Change has exact source proof and current integration
  authority, but its delivery tasks remain incomplete
- **THEN** source integration and accepted closeout may proceed
- **AND** those tasks remain incomplete in the same active Change.

#### Scenario: a completed Change remains active

- **WHEN** official progress reports all declared tasks complete before archive
- **THEN** source acceptance remains valid and archive is eligible
- **AND** only the native archive effect moves the active carrier into history.

#### Scenario: archive is requested before obligations are complete

- **WHEN** an author requests archive with remaining official Change tasks
- **THEN** ETHOS rejects archive with `openspec_change_incomplete:<change>`
- **AND** neither task progress nor Git refs is rewritten to manufacture completion.

#### Scenario: historical archives use an older shape

- **WHEN** a historical archive contains obsolete names, metadata or task layout
- **THEN** ETHOS preserves it as non-authorizing history
- **AND** current admission does not replay its historical workflow.

#### Scenario: archive updates a declared projection input

- **WHEN** official archive changes canonical source bytes used by a declared
  source-binding projection
- **THEN** the same Git effect includes only the exact derived binding update
- **AND** the authored graph meaning and unrelated files remain unchanged.

#### Scenario: archive projection is stale or altered

- **WHEN** the declared projection does not match its preimage source or the
  proposed postimage changes more than the exact derived bindings
- **THEN** ETHOS rejects the effect before CAS
- **AND** native-operation changes are compensated without erasing a supplied
  authoring overlay.

### Requirement: Intake Adapter Projection Boundary

Intake and Backlog provider state SHALL remain input Attestations or read-only
projection rather than repository truth.

#### Scenario: Intake provider reports done state

- **WHEN** an intake provider reports a task complete
- **THEN** the occurrence may be preserved and selected for a successor
  Commitment
- **AND** it does not replace OpenSpec readiness, executed proof, or exact
  operation Attestation queries

### Requirement: Optional tool adapters remain replaceable

Optional runners, graph systems, task ledgers, workflow frameworks, and method
packs MAY project into Commitment, Attestation, Facts, or derived plans. Their
commands, hidden stores, task state, and phase names SHALL NOT become ETHOS
lifecycle or semantic roots.

#### Scenario: Adapter profile is reported

- **WHEN** an optional adapter emits a result
- **THEN** it remains an input or derived projection
- **AND** it cannot replace Commitment, Attestation, proof, or Git-native Work
  Lane semantics

#### Scenario: External workflow frameworks are classified

- **WHEN** ETHOS evaluates an external workflow framework
- **THEN** useful values may map into the two-root model or derived plans
- **AND** the framework command plane and hidden state remain non-authoritative

### Requirement: Protected ref hooks bind semantic evaluation to promoted control

ETHOS SHALL retain the accepted checkout as the fail-closed shell-hook boundary.
For candidate promotion, semantic ref admission SHALL run in a clean linked
checkout of the configured candidate at the exact promoted HEAD. Hooks SHALL
consume public closeout's prepared accepted-head decision, not reconstruct proof
or topology or require protected refs to equal the promoted object already,
except as the requirement "Hooks read an absent accepted branch's creation
first" states.

#### Scenario: candidate control implementation differs from accepted checkout

- **GIVEN** the accepted checkout contains an older control implementation
- **AND** the configured candidate checkout is clean, bound to the configured
  candidate branch, and resolves to the promoted candidate head
- **AND** the candidate changes admission or proof-policy behavior
- **WHEN** official accepted-root closeout advances the accepted ref
- **THEN** the protected hook SHALL run the candidate-tree semantic evaluator
  against the candidate head
- **AND** it SHALL bind runner source, candidate checkout, candidate head, and
  transition fields explicitly
- **AND** it SHALL consume the same prepared ref intent and proof decision as
  closeout
- **AND** it SHALL not reject solely because accepted-old source would compute
  a different policy result.

#### Scenario: candidate semantic runner cannot be bound

- **GIVEN** a move of the accepted ref, or of the release branch that mirrors
  it, that no recorded effect has prepared and that the requirement "An absent
  accepted branch is created at the release head" does not admit
- **WHEN** the configured candidate checkout is missing, dirty, detached,
  stale, or its semantic runtime cannot be bound to that checkout
- **THEN** the accepted-ref hook SHALL reject the transition
- **AND** it SHALL not fall back to accepted-old semantic source
- **AND** it SHALL project the complete public closeout command required to
  repair or retry the exact transition.

#### Scenario: changed managed shell hook bootstraps an accepted-to-release mirror

- **GIVEN** the candidate `.ethos/release.toml` declares `[release] mirror = "accepted_ff"`
- **AND** the candidate changes the tracked `reference-transaction` shell hook
- **AND** the incumbent shell can admit the accepted transition only through the
  candidate semantic runner
- **WHEN** official closeout performs the hook deployment bootstrap
- **THEN** it SHALL advance the accepted ref through an ordinary exact-intent,
  proof-bound compare-and-swap
- **AND** it SHALL synchronize the accepted checkout before advancing the
  release mirror through the promoted shell hook
- **AND** it SHALL not use a direct ref update, hook disablement, or hook-path
  override
- **AND** it SHALL report incomplete release-mirror bootstrap residue rather
  than accepted closeout when the second transition cannot complete.

#### Scenario: an exact protected object is pushed after local closeout

- **GIVEN** public closeout admitted and post-observed an exact signed candidate
  object through its prepared ref intent
- **WHEN** pre-push evaluates that same object for the declared protected role
- **THEN** the hook SHALL consume the admitted object and proof identity
- **AND** it SHALL not demand an additional hook-local role transition or a
  circular local-ref equality condition.

### Requirement: Lifecycle mutation has one semantic owner

ETHOS SHALL expose each lane lifecycle and retirement operation from its owning
adapter module. Public CLI routing SHALL call that owner directly and SHALL NOT
reconstruct an equivalent Runtime graph in a forwarding facade.

#### Scenario: CLI invokes a lifecycle operation

- **WHEN** a lane refresh or retirement command resolves its implementation
- **THEN** it SHALL call the semantic owner directly
- **AND** no compatibility forwarding function, re-export, alias, service locator,
  or Runtime-composition factory SHALL remain.

#### Scenario: adapter behavior needs a test seam

- **WHEN** a test replaces one effectful dependency
- **THEN** it SHALL patch the semantic owner module directly
- **AND** production APIs SHALL NOT carry a Runtime object or runtime parameter.

#### Scenario: retirement reads lease state

- **WHEN** retirement evaluates current leases
- **THEN** it SHALL reuse the canonical repository status lease projection
- **AND** a second SQLite-only lease reader SHALL NOT remain.

### Requirement: Adopter Release Metadata Remains Profile Bounded

ETHOS SHALL NOT infer product release semantics from the presence of a generic
tool configuration file, and SHALL read a release version only from a committed
`VERSION`, a `package.json` `version`, or a static `[project].version`, returning
missing, dynamic, malformed, or conflicting sources as structured gaps.

#### Scenario: Runtime-files adopter is audited

- **WHEN** an adopted repository has `pyproject.toml` without `[project]`, a
  `[tool.<name>]` table that declares `distribution = "runtime-files"`, and no
  `VERSION` file or `package.json` version
- **THEN** schema audits do not execute ETHOS product-only release policy
- **AND** direct release inspection reports `release_version_source_missing` as a
  structured gap, not a Python traceback
- **AND** invalid release-policy TOML is likewise returned as a structured gap

### Requirement: Attestations use one deterministic Git set carrier

The sole current Attestation carrier SHALL be a canonical hash-sharded Git tree selected by
`refs/ethos/attestations-set`. Its root SHALL be a deterministic parentless commit over fixed
metadata. An update SHALL be exactly the observed set without the members whose lifetime has ended,
united with validated canonical members, followed by exact CAS. A member whose canonical bytes
exceed 1 MiB SHALL NOT be added.

#### Scenario: Concurrent writers add different Attestations

- **WHEN** one writer loses the set-ref CAS race
- **THEN** it re-observes the selected set and recomputes the deterministic union
- **AND** the successful root contains both immutable members

#### Scenario: A member is added repeatedly or collides

- **WHEN** canonical bytes for an existing identity are added again
- **THEN** the root is unchanged
- **AND** different bytes for the same identity fail closed

#### Scenario: Set membership is evaluated

- **WHEN** an Attestation exists in the selected set
- **THEN** membership proves preservation only
- **AND** an operation still validates predicate, payload, relations, verifier, bindings, validity,
  and selected Commitment

#### Scenario: A member exceeds the size bound

- **WHEN** a writer offers a member whose canonical bytes exceed 1 MiB
- **THEN** the update fails closed with `attestation_member_too_large`
- **AND** the selected root is unchanged

#### Scenario: Ended members leave the set

- **WHEN** an update observes members whose lifetime has ended
- **THEN** the new root omits them and keeps every member whose lifetime continues
- **AND** a writer that loses the CAS race recomputes both the removal and the union

### Requirement: Non-authoritative Attestation stores are not current readers

The Git-native set selected by `refs/ethos/attestations-set` SHALL be the sole
current Attestation carrier. Git-common staging or caches SHALL NOT select
current proof. Historical Claim and Chronicle bytes SHALL remain retrievable
from Git history without requiring copies in the current workspace.

#### Scenario: A stale local Attestation exists

- **WHEN** a record is absent from the selected Git set
- **THEN** current readers and effects ignore it as proof
- **AND** neither its location nor a profile evidence-root declaration promotes it.

#### Scenario: The worktree has no evidence directory

- **WHEN** a valid Attestation is recorded or selected
- **THEN** the existing Git-native set validates and returns it
- **AND** the operation leaves the worktree index and files unchanged.

### Requirement: Shared external process execution has one adapter owner

ETHOS SHALL execute shared external argv commands through one provider-neutral
process adapter. The Git adapter SHALL own only Git executable resolution and
Git-specific semantics; it SHALL NOT own the generic command runner used by
OpenSpec, hooks, runtime activation, or host-native authorities. Process
creation failures SHALL preserve the exact argv, working directory, and
operating-system cause at the public diagnostic boundary.

#### Scenario: A non-Git command cannot be created

- **WHEN** an ETHOS adapter invokes an exact non-Git command and the operating
  system rejects process creation
- **THEN** the failure is classified as process execution rather than Git
  execution
- **AND** its evidence contains the exact argv, working directory, and original
  operating-system cause.

#### Scenario: Git process creation fails

- **WHEN** the Git adapter resolves Git but the operating system rejects that
  exact process creation
- **THEN** the public failure retains Git-specific classification
- **AND** the same exact argv, working directory, and original operating-system
  cause remain available.

### Requirement: Git and Forge commit-policy transports remain thin

The installed `commit-msg` and `pre-push` hooks and native GitHub and GitLab CI
projections SHALL transport exact Git coordinates into the same package-runtime
commit-policy admission owner. No transport SHALL parse the subject expression,
walk a distinct revision range, keep policy state, or define provider-local
exceptions.

#### Scenario: Lifecycle consumers admit a completed replay

- **WHEN** refresh has produced a proposed commit from an exact candidate base
- **THEN** it invokes one complete replay-admission operation with the selected
  candidate policy and exact coordinates
- **AND** the admission owner derives the range, judges each object, and checks
  required signer trust without exposing those internal steps to refresh
- **AND** refresh preserves its own compensation and Git-effect boundaries.

#### Scenario: Hook installation converges the complete launcher set

- **WHEN** `ethos hook install` activates a package runtime
- **THEN** the immutable generation contains exact launchers for `commit-msg`,
  `pre-commit`, `pre-push`, and `reference-transaction`
- **AND** activation, rollback, cleanup, and status treat that set as one
  generation rather than modifying a current generation in place.

#### Scenario: Candidate hook semantics await acceptance

- **WHEN** a Work Lane adds a hook capability that is absent from the exact
  selected accepted runtime
- **THEN** observation validates the incumbent generation through that selected
  package's own hook contract
- **AND** the candidate capability remains pending until accepted source or an
  immutable package built from it performs the next activation transaction.

#### Scenario: The exact selected runtime is already reusable

- **WHEN** hook activation observes a selected immutable runtime whose build,
  manifest, platform, architecture, dependency-lock digest, and retained wheel
  match the requested package runtime
- **THEN** it reuses that generation before requiring another Python image
  source
- **AND** any mismatch continues through fresh materialization rather than
  accepting stale runtime bytes.

#### Scenario: Pre-push receives several updates

- **WHEN** Git supplies multiple branch or tag update records on standard input
- **THEN** the hook evaluates every non-delete update independently through the
  shared range owner and blocks if any report is non-passing
- **AND** delete records do not create a fictitious commit range.

#### Scenario: Local pre-push is bypassed

- **WHEN** a contributor invokes `git push --no-verify`
- **THEN** GitHub and GitLab CI invoke the public commit-range admission command
  over their exact integration event coordinates
- **AND** neither provider carries a copied regular expression, range walker, or
  commit-policy state machine.

#### Scenario: Provider event is not an integration event

- **WHEN** a manually dispatched or observational workflow has no exact base and
  proposed commit pair
- **THEN** the provider does not fabricate commit-range success
- **AND** other repository gates may run without claiming integration-range
  enforcement for that event.

#### Scenario: Configured identity policy is enabled

- **WHEN** the repository independently enables configured author and committer
  identity checks
- **THEN** identity validation consumes the introduced commit sequence already
  derived by the commit-range owner
- **AND** it owns no second range derivation helper.

### Requirement: Native process records preserve resource identity semantics

ETHOS SHALL distinguish a Unix socket inode from a complete filesystem
device/inode identity when consuming native process observation. Valid socket
records SHALL NOT invalidate an otherwise complete scan or fabricate filesystem
references. Filesystem identities and incomplete-observation rejection SHALL
remain owned by the existing process adapter.

#### Scenario: A supervising process owns an unnamed Unix socket

- **WHEN** native observation identifies a Unix socket with a valid inode but
  no filesystem device field
- **THEN** ETHOS accepts that record without inventing a filesystem identity
- **AND** still detects regular files and directories consumed by live processes.

#### Scenario: A resource cannot be identified safely

- **WHEN** a regular file or directory lacks its device/inode pair, a socket
  inode is malformed, or observation reports inaccessible or unknown state
- **THEN** ETHOS rejects the incomplete observation
- **AND** reviewed retirement remains blocked without deleting content.

### Requirement: Attestation materialization avoids member-linear process creation

The existing Git set owner SHALL construct canonical set trees using bounded
native batch invocations rather than one process per member. It SHALL preserve
exact bytes, modes, object-format identity, caller index and deterministic CAS
union semantics. Temporary inputs SHALL have one bounded owner and be removed
on normal and exception exits.

#### Scenario: Set grows while repository contents remain unchanged

- **WHEN** a writer records canonical members into an existing selected set
- **THEN** Git process count for blob and index construction does not grow with member count
- **AND** the resulting set is byte-identical to native canonical construction
- **AND** the caller's index and worktree remain unchanged

#### Scenario: Batch fails or CAS loses

- **WHEN** native materialization fails or another writer wins the ref CAS
- **THEN** failure does not move the selected ref or overwrite the caller index
- **AND** owned staging is removed and a losing CAS reobserves the current union

### Requirement: Pure Attestation reuse does not reuse current authority

Attestation readers MAY reuse successful canonical validation of identical raw
bytes in bounded process-local memory. Each read SHALL freshly observe selected
membership, object bytes and framing. Ref, predicate, policy, identity, validity
and effect admission SHALL remain fresh. Missing objects, malformed reads and
invalid changed bytes SHALL fail identically with warm or empty reuse state.

#### Scenario: Identical members are read repeatedly

- **WHEN** a reader observes identical bounded-size canonical bytes again
- **THEN** pure canonical validation is reused without changing the returned values
- **AND** cold reads, eviction and oversized uncached members produce the same meaning

#### Scenario: Current selection or observation changes after a warm read

- **WHEN** the selected ref changes, a member disappears or native object reading fails
- **THEN** the new selection or failure is observed instead of a prior cached verdict
- **AND** no historical value authorizes an effect

### Requirement: One commit integrity admission owner

Native Git hooks, generated commit creation, range admission and CI SHALL consume
one compiled commit policy. A mutable local switch SHALL NOT silently disable
tracked identity or signature obligations. Only the exact introduced range is
checked; admission SHALL report which policy and verification were applied.

#### Scenario: Message hook is bypassed

- **WHEN** an invalid commit reaches push or CI without message-hook admission
- **THEN** the common object/range validator rejects the declared violation

#### Scenario: Existing history is outside integration

- **WHEN** a valid new range follows unrelated historical identity differences
- **THEN** admission evaluates the new range without re-auditing all history

#### Scenario: Observed capability matches enforcement

- **WHEN** status reports commit integrity capabilities
- **THEN** it distinguishes declared constraints, armed transports and actual verification

### Requirement: Attestation evidence bytes use released local custody

ETHOS SHALL store evidence bytes outside the Attestation set, in a content-addressed store in the
Git common directory that is never tracked or published. A member SHALL bind each stored file as
`custody:sha256:<digest>` in its evidence references. Stored bytes SHALL be deleted once no selected
member binds their digest.

#### Scenario: Evidence is recorded

- **WHEN** a record declares `custody:sha256:<digest>` and supplies a file with exactly that digest
- **THEN** the file is stored byte-exact under its digest and the member is added
- **AND** the worktree index, tracked files and remotes are unchanged

#### Scenario: Declared evidence is missing or differs

- **WHEN** a declared custody digest has neither stored bytes nor a supplied file with that digest
- **THEN** the record fails closed before any effect

#### Scenario: Evidence is released

- **WHEN** the last selected member that binds a custody digest leaves the set
- **THEN** the stored bytes for that digest are deleted
- **AND** bytes still bound by another member remain

#### Scenario: A record races the deletion of its evidence

- **WHEN** a record binds bytes that a concurrent update is deleting
- **THEN** the record waits for the deletion and stores its bytes again
- **AND** a cleanup failure after a swap is reported without failing the update

#### Scenario: A failed cleanup left unbound bytes

- **WHEN** a cleanup failure after a swap left bytes that no selected member binds
- **THEN** the next set update that holds the custody lock deletes them
- **AND** no caller action is needed to recover from the reported gap

#### Scenario: An update fails after storing evidence

- **WHEN** an update stores custody bytes and then exhausts its exact-CAS retries
- **THEN** the stored bytes that no selected member binds are deleted
- **AND** the update still fails with `attestation_set_cas_retry_exhausted`

### Requirement: Forge review observation uses declared API coordinates

Review observation for a declared GitHub or GitLab peer SHALL run that provider's native client
noninteractively within a bound. It SHALL resolve the peer's web repository from local connection
metadata only, never from tracked configuration. SSH-only coordinates and failed or unavailable
queries SHALL remain unknown, and a plain Git peer has no review system. Neither coordinates nor
client credentials SHALL grant deletion authority.

#### Scenario: A peer is reachable only over SSH

- **GIVEN** a declared GitLab peer with an SSH Git remote and no local key
- **WHEN** publication retirement observes its open reviews
- **THEN** the review state is unknown with reason `forge_repository_unresolved:<name>`
- **AND** its next action is `git config --local remote.<name>.forgeRepository <web-url>`
- **AND** the proposal ref is not deleted.

#### Scenario: A local key names the web repository

- **WHEN** the local `remote.<name>.forgeRepository` holds a valid credential-free web URL
- **THEN** review observation uses it before the Git remote

#### Scenario: An http remote names the web repository

- **WHEN** a peer's Git remote is an `http` or `https` URL without userinfo and no local key exists
- **THEN** review observation uses that URL with its scheme, host and port, without one trailing
  `/` and `.git`

#### Scenario: A credentialed remote refuses

- **WHEN** a peer's Git remote carries userinfo
- **THEN** resolution refuses with `forge_repository_credentialed:<name>` and never repeats the URL

### Requirement: Process text is UTF-8 whatever the host locale

The process adapter SHALL decode a command's text output and encode its text
input as UTF-8 unless the caller declares the encoding that the command always
writes. The host locale SHALL NOT select a process text encoding.

#### Scenario: A host locale differs from UTF-8

- **WHEN** a command writes UTF-8 text on a host whose locale encoding is GBK or
  code page 1252
- **THEN** the adapter returns the same text as on a UTF-8 host
- **AND** text the adapter writes to the command's standard input is UTF-8.

### Requirement: Hooks read an absent accepted branch's creation first

For a move of the accepted branch from a zero old value that no recorded effect
has prepared, the accepted-ref hook SHALL read whether the requirement "An
absent accepted branch is created at the release head" admits it before it asks
for public closeout's prepared accepted-head decision.

#### Scenario: A zero old value is read before the closeout decision

- **GIVEN** a move of the accepted branch whose transaction reports a zero old value
- **AND** no recorded effect has prepared it
- **WHEN** the accepted-ref hook evaluates the move
- **THEN** it SHALL read whether the requirement "An absent accepted branch is created at the
  release head" admits the move
- **AND** it SHALL ask for public closeout's prepared accepted-head decision only when that
  requirement does not admit it.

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

### Requirement: A declared peer's forge coordinates and jobs are read by the product

The forge leaves SHALL resolve a declared peer's coordinates through the resolution that review
observation uses and SHALL read or retry one GitLab job by id through the provider's native client,
noninteractively and within a bound. A retry SHALL be admitted only when the job's raw status word
is `failed` or `canceled` and its commit equals the expected head, SHALL record local evidence of
its request and outcome, and SHALL be posted at most once per job id.

#### Scenario: Coordinates of a declared peer

- **WHEN** a coordinates read names a declared peer whose remote resolves to a web repository
- **THEN** it answers the provider, web URL, repository path, API base and encoded project

#### Scenario: Coordinates of a peer reachable only over SSH

- **WHEN** a coordinates read names a declared peer with only an SSH remote and no local
  `forgeRepository` key
- **THEN** the peer stays unresolved with the existing `forge_repository_unresolved:<name>` gap and
  a next action that sets that key

#### Scenario: A retry of a job at another commit

- **WHEN** a retry names a job whose commit differs from `--expect-head`, whatever its status word
- **THEN** it refuses with `forge_job_head_mismatch` and writes nothing

#### Scenario: A second retry of one job

- **WHEN** a retry names a job at the expected head whose local record already holds a retry
  request, whatever that request's outcome
- **THEN** it refuses with `forge_job_retry_recorded` and writes nothing

#### Scenario: A retry of a job whose status word is not retryable

- **WHEN** a retry names a job at the expected head, with no recorded retry, whose raw status word
  is not `failed` or `canceled`
- **THEN** it refuses with `forge_job_not_retryable:<word>` and writes nothing

#### Scenario: An authorized retry

- **WHEN** an admitted retry runs with `--apply --authorize`
- **THEN** it records the request before posting it and the outcome after
- **AND** it answers the new job as the job reader reads it

#### Scenario: A retry whose answer is lost

- **WHEN** the retry request is refused, late or answered with malformed data
- **THEN** the outcome is unknown, the record keeps the unknown outcome, and the next action reads
  the job's pipeline instead of retrying again

#### Scenario: A job action on a GitHub peer

- **WHEN** a job read or a retry names a GitHub peer
- **THEN** it refuses with `forge_job_action_unsupported:github`
