# ETHOS Command Plane

## Purpose

ETHOS SHALL expose the public command plane without owning repository lifecycle
semantics.

## Requirements

### Requirement: Public Command Plane

ETHOS SHALL keep the normal user workflow under six public commands: `ethos adopt`, `ethos status`,
`ethos plan`, `ethos prove`, `ethos land`, and `ethos publish`. Accepted-head admission is an exact
`ethos land --closeout` operation, not a seventh workflow command or a hidden Git-hook procedure.
The additional `ethos mcp --root <repo>` command SHALL launch a protocol transport over the same
application operations without creating lifecycle authority.

#### Scenario: Cyclopts exposes the terminal root surface

- **WHEN** the root CLI help is rendered
- **THEN** it exposes the six workflow commands and the MCP transport launcher
- **AND** `ethos status` is the single bounded reader
- **AND** maintainer mechanics remain hidden or semantically namespaced
- **AND** `ethos --help --json` prints the root operation catalog as one result within the declared
  `help` payload budget, and `ethos <command> --help --json` prints that command's part

#### Scenario: TransitionPlan is the single transition projection

- **WHEN** `ethos plan --json` compiles the current Commitment, repository facts, and declared nodes
- **THEN** it returns one deterministic `transition_plan`
- **AND** no parallel workflow-runtime or domain-contract read model is emitted

#### Scenario: Default payloads stay bounded

- **WHEN** any command's JSON result would exceed its declared default payload budget
- **THEN** the command preserves `verdict`, `state`, `summary`, `required_gaps`, `next`,
  `next_action`, `continuation`, `missing_facts_or_evidence`, and `user_decision_required`
- **AND** `data` keeps the command's own small entries, such as receipts, paths and evidence
  references, and the scalar fields of a larger mapping
- **AND** a top-level `bound` names the digest-bound detail artifact of the full result, each
  failing step's id, exit code and first 20 output lines, and the entries it shortened or moved,
  with counts of what was omitted
- **AND** detail older than seven days is removed whenever new detail is written
- **AND** detail is a cache, not an effect: when it cannot be written, the result stays inline,
  names the reason in `bound.detail_unavailable`, and still fits
- **AND** a result that would still exceed its budget is truncated with counts, never refused
- **AND** no alternate reader command or truth source is introduced

#### Scenario: The next step is structured data

- **WHEN** a result selects a next step
- **THEN** `next` names its kind (`command`, `instruction`, `decision` or `done`), and a `command`
  carries the exact ETHOS argv, its effects ordered from `read`, `remote-read`, `execute`,
  `local-evidence-write`, `local-write` and `host-write` to `remote-write` and the unbounded
  `opaque`, whether it is destructive, its authorization, the values its flags bind (root, head,
  candidate head, receipt, plan digest and lease expiry), as `form` the catalog operation a root
  argv selects, empty for any other step, and why
- **AND** a root step's effects, destructiveness and authorization are its catalog operation's; for
  any other argv, the authorization is the strongest authority token in the argv (`attestation`,
  `confirm-irreversible`, `authorize` or `apply`), `none` without one, or `human` for a decision or
  an opaque step; the result schema also admits `delegation`, which no step emits yet
- **AND** `destructive` says whether the argv selects the deletion of something it does not
  recreate; cleanup that another operation performs under a liveness check is not counted, and that
  operation reports it in its result
- **AND** `next_action` renders the same step for humans
- **AND** a decision whose text is one exact ETHOS argv carries that argv, its effects,
  `destructive` and binding, with authorization `human`: the argv is what a person approves, and no
  reader runs it without that approval

#### Scenario: A result names its runtime

- **WHEN** any command returns a JSON result
- **THEN** `summary.runtime` names the product version, distribution version and source commit of
  the committed build that produced it

#### Scenario: a reader derives continuation

- **WHEN** current authoritative facts are sufficient to select the next boundary
- **THEN** the schema-version-`3` result preserves `state` and `required_gaps`, exposes one
  `next_action`, and derives exactly one `continuation`: `continue`, `await-user`, `blocked`, or
  `done`
- **AND** `missing_facts_or_evidence` derives from `required_gaps` only when `verdict=unknown`,
  while `user_decision_required` names required judgment
- **AND** Continuation is recomputed rather than stored as lifecycle truth

#### Scenario: accepted closeout remediation is directly executable

- **WHEN** accepted-head admission is blocked by missing proof, missing external verification, stale
  coordinates, or an unapplied exact effect
- **THEN** status, plan, land, and hook projections SHALL expose the same single complete
  `ethos ...` command
- **AND** that command SHALL bind the current root, expected accepted HEAD, candidate HEAD, and any
  required receipt path
- **AND** it SHALL contain no prose-only instruction or placeholder token.

### Requirement: Cyclopts And API Own Interface Semantics

The operation catalog SHALL declare the name, parameters, help and selection of every command but
the `mcp` transport launcher once, for the root commands and the group commands alike; Cyclopts
SHALL render them through one generic adapter, and the in-process operation API SHALL select
through the same catalog. ETHOS SHALL NOT maintain a parallel command registry, lazy report-handler
DSL, re-export facade, or command-shaped quality plane.

#### Scenario: A command signature changes

- **WHEN** a public operation changes its parameters or help
- **THEN** CLI, SDK metadata, generated docs, and protocol projections derive from the same
  operation declaration
- **AND** a root operation's keyword signature that differs from its request model fails the catalog
  table test

#### Scenario: ETHOS runs from an installed wheel

- **WHEN** the package runs outside a source checkout
- **THEN** packaged lifecycle and gate resources remain available
- **AND** command discovery still comes from the catalog and Cyclopts declarations, not a packaged
  command registry

#### Scenario: The command reference is generated from the command tree

- **WHEN** the catalog changes a command, its parameters or its help
- **THEN** `docs/reference/commands.md` is rendered again by Cyclopts' own documentation generator
  from the whole command tree, the hidden groups included, under the page's front matter and
  header
- **AND** `.gitattributes` marks the page `linguist-generated`, so the formatters and the prose
  gate leave its bytes to the generator and the page-length ceiling does not bind it
- **AND** a committed page that differs from a rendering in a fresh process fails the repository's
  architecture tests, which name the command that renders it

### Requirement: Prove Is The Singular Quality Execution Surface

Quality checks SHALL be selected by gate ID through `ethos prove --gate <gate-id>`.
`system/gates.toml` SHALL bind each gate to concrete Python providers or an external
owner command without looping back through another ETHOS command.

#### Scenario: One focused gate is requested

- **WHEN** `ethos prove --execute --gate <gate-id> --json` runs
- **THEN** the declared provider or external adapter executes directly
- **AND** the proof evidence records the gate ID, adapter identity, verdict, and
  diagnostics
- **AND** no `ethos quality` command is registered or invoked

### Requirement: CLI Surface Delegation

The CLI SHALL compose output and UX while delegating semantics to contracts, operations, repository
policy, and adapters; one generic adapter SHALL derive every catalog command, root and group, from
the operation catalog.

#### Scenario: CLI package is scanned

- **WHEN** architecture tests inspect imports
- **THEN** the generic adapter and the `mcp` launcher, the only command modules, call concrete
  operation and adapter owners
- **AND** no command registry or routing table besides the operation catalog, no generic report
  compiler and no CLI subprocess loopback exists

### Requirement: Retired Family Command Vocabulary

ETHOS SHALL reject retired family-style command prefixes from governed docs.

#### Scenario: Retired capability command appears

- **WHEN** governed docs contain `ethos governance`, `ethos workspace`,
  `ethos agent`, `ethos project`, `ethos kernel`, or `ethos node` as a command
- **THEN** the command-surface and documentation gates report a required gap

### Requirement: Proof Command State Semantics

The public result envelope has no top-level `ok` field; `verdict` is the sole
public authorization result.

`ethos prove` SHALL distinguish readiness, exact execution, and recoverable
lifecycle-plan failure while projecting one command owned by the responsible
transition.

#### Scenario: Planning proof is ready

- **WHEN** `ethos prove --json` completes without executing gates
- **THEN** the CLI reports `verdict=pass` and `state=ready` for successful readiness
- **AND** the CLI reports `executed=false`

#### Scenario: Executed proof is proven

- **WHEN** `ethos prove --execute --json` completes with all gates passing
- **THEN** the CLI reports `verdict=pass` and `state=proven`
- **AND** the CLI reports `executed=true`

#### Scenario: Exact committed archive leaves a stale Lease

- **WHEN** proof planning observes a stale Work Lane Lease whose current HEAD is
  the exact recoverable archive post-image
- **THEN** proof blocks with the stale-Lease gap
- **AND** `next_action` is the exact `ethos lane archive-change` command bound to
  the Change and independently observed expected Git HEAD
- **AND** it does not direct the operator to repository adoption.

#### Scenario: Other stale Lease state remains non-destructive

- **WHEN** proof planning observes Lease staleness that is not an exact archive
  post-image
- **THEN** proof directs the operator to `ethos lane status --json`
- **AND** it does not infer archive recovery or adoption authority.

### Requirement: Governed transition commands fail closed on blocking verdicts

ETHOS transition commands that gate proof, land, or publish SHALL expose blocking verdicts through
both command JSON and process exit status 1, unless their catalog operation exits as an observation,
which exits 0 on every verdict. Any command SHALL exit 2 for a request that does not parse or
selects no operation, and 3 for a result it cannot deliver.

#### Scenario: gapped proof refuses through process status

- **WHEN** `ethos prove --expect-head <non-current-head> --json` runs
- **THEN** the JSON payload reports `verdict=block`
- **AND** the payload includes `expected_head_mismatch` in `required_gaps`
- **AND** the process exits with non-zero status

#### Scenario: A preview observes and its apply enforces

- **WHEN** `ethos land --closeout --json` and its apply with `--apply --authorize` both block
- **THEN** the preview exits 0 and the apply exits 1

#### Scenario: Usage and delivery failures exit apart from verdicts

- **WHEN** a root request selects no operation, sets a field its operation does not take or does not
  parse
- **THEN** the command exits 2 with a `usage_refused` result, as JSON under `--json`
- **AND** a result whose frame cannot be written exits 3

### Requirement: Protected roots are observe-only by default

Protected-root shell pre-run admission SHALL deny unknown mutation-capable
commands unless the command is explicitly classified as read-only or binds its
tracked paths through prewrite admission.

#### Scenario: unknown shell command targets a protected root

- **WHEN** a shell pre-run check sees an unclassified command in an accepted,
  candidate, or release root without bound paths
- **THEN** ETHOS blocks the command as protected-root mutation risk
- **AND** the caller must route the change through an owned Work Lane and
  `ethos lane prewrite`

### Requirement: Work Lane writes are exact lease-generation bound

Tracked Work Lane writes SHALL require an active Work Lane lease and an
invocation holder reference matching its exact lane ref, holder ref, positive
generation, and expiry. The mutation request SHALL bind the fresh Work Lane HEAD
as an independent Git fact rather than persisting it in the Lease.

#### Scenario: invocation binding is stale or foreign

- **WHEN** `ethos lane prewrite` runs with a different lane ref, holder ref,
  generation, or expiry than the current Lease, or with a stale independently
  observed Git HEAD
- **THEN** the report blocks the write with the corresponding exact-binding gap
- **AND** visibility of the Work Lane does not authorize write, land, retire, or
  cleanup

### Requirement: Semantic Lane Lifecycle Groups

ETHOS SHALL group Lease, handoff, retirement, and archive transitions under the
single `ethos lane` command family. Official Change creation and artifact
completion SHALL remain owned by the OpenSpec command plane; ETHOS SHALL NOT
advertise a parallel Change-authoring command or intent carrier.

#### Scenario: Lane lifecycle commands are grouped

- **WHEN** maintainers inspect `ethos lane --help`
- **THEN** linked retirement is exposed by `ethos lane retire landed` and
  `ethos lane retire superseded`
- **AND** exact absorbed unbound-ref retirement is exposed only by
  `ethos lane retire absorbed-ref`
- **AND** Lease lifecycle, handoff, and archive remain under
  `ethos lane lease`, `ethos lane handoff`, and `ethos lane archive-change`
- **AND** official Change creation and artifact completion remain owned by the
  OpenSpec command plane

#### Scenario: A Work Lane has no active Change

- **WHEN** current resolution observes an owned Work Lane with no active official Change
- **THEN** the single next action is the exact official `openspec new change <id>` command when the identifier is supplied by the caller
- **AND** ETHOS does not synthesize proposal, spec, design, task, scope, lineage, or Commitment files

#### Scenario: An active Change is incomplete

- **WHEN** the selected official Change reports its next ready artifact
- **THEN** the single next action names the corresponding official OpenSpec instructions command
- **AND** the machine gap preserves the exact incomplete artifact boundary

### Requirement: Candidate ref movement is proof-bound

Candidate ref movement SHALL be protected by executed proof bound to the new
candidate head, just like accepted-root closeout.

#### Scenario: raw candidate ref update lacks executed proof

- **WHEN** a ref update attempts to move `candidate/dev` without sanctioned ETHOS
  land semantics and executed proof for the new head
- **THEN** the reference-transaction admission blocks the ref movement
- **AND** sanctioned land may proceed only through the explicit ETHOS ref-move
  allowance after its own proof checks

#### Scenario: official candidate refresh carries scoped ref-move context

- **WHEN** `ethos lane candidate --refresh-from-accepted --apply --authorize`
  resets a clean candidate worktree to the accepted root under an armed
  reference-transaction hook
- **THEN** the reset carries the scoped official ref-move allowance
- **AND** the command still requires `--expect-head` and reports
  `candidate_refresh_from_accepted_failed` if the reset fails

#### Scenario: A refresh that would drop candidate commits needs confirmation

- **WHEN** `ethos lane candidate --refresh-from-accepted --apply --authorize` would move a candidate
  head that the accepted branch does not contain
- **THEN** it refuses with `candidate_refresh_unaccepted_commits` before any ref effect
- **AND** its next action is the same command with `--confirm-irreversible`, for a person to
  approve, and that form is destructive

### Requirement: Publish reports local readiness without remote publication

`ethos publish` SHALL report local publish readiness and deferred remote
publication as separate facts, using current state vocabulary only.

#### Scenario: local publish readiness is available but remote push is deferred

- **WHEN** `ethos publish --json` runs without applying a remote push
- **THEN** the state is `local_publish_ready` when local gates are satisfied
- **AND** `remote_push` is `not_performed`
- **AND** hosted CI success is not claimed
- **AND** the payload does not expose retired publish-state vocabulary

### Requirement: Attestation record and query project one set contract

The public command plane SHALL expose one narrow record, query and release surface over the
Attestation set. Record SHALL issue from explicit canonical input or validate an existing
Attestation, store its declared custody evidence, then exact-CAS union it. Query SHALL filter the
selected set by exact semantic fields without creating selection, workflow, or task state. Release
SHALL remove one open-predicate member by exact CAS.

#### Scenario: An input occurrence is recorded

- **WHEN** explicit source occurrence coordinates, predicate, subject, verifier, payload, relations,
  and bindings are valid
- **THEN** the command issues one canonical Attestation and adds it idempotently
- **AND** structured output returns set root and Attestation identity

#### Scenario: Unknown input is queried

- **WHEN** its payload or relation kind is not understood by an effect evaluator
- **THEN** query returns the preserved canonical value
- **AND** no command projection describes it as authoritative

#### Scenario: An oversized input is recorded

- **WHEN** the canonical input exceeds the member size bound and the selected set does not hold it
- **THEN** record refuses it with `attestation_member_too_large`
- **AND** names custody evidence as the carrier for its bytes

#### Scenario: An existing oversized member is replayed

- **WHEN** the canonical input exceeds the member size bound and the selected set already holds it
- **THEN** record reports the member unchanged
- **AND** the set root is unchanged

#### Scenario: An open-predicate member is released

- **WHEN** its verifier, or an actor that names reviewed content and a reason, applies release
- **THEN** the member leaves the selected set and its unbound custody bytes are deleted
- **AND** structured output returns the previous and the new set root

#### Scenario: Release is not admitted

- **WHEN** another actor omits reviewed content or a reason, or the member has a product lifetime
- **THEN** release refuses without changing the set or custody
- **AND** a writer that loses the CAS race recomputes both the removal and the union

### Requirement: Publish is the sole remote Git object projection command

`ethos publish` SHALL alone compile, persist and apply remote Git object effects. It SHALL select
typed targets from positive repository topology; bind exact local objects and proof Attestations;
persist one content-addressed request, applied only by its receipt; recheck all targets before
effects; apply peer-local exact CAS; and attest partial or complete results in machine-readable
form. Tags and protected branches SHALL be modes of this command, not separate commands or hook
exceptions.

#### Scenario: dry-run creates one immutable request

- **WHEN** a caller requests remote projection with exact local and peer facts
- **THEN** `ethos publish` SHALL return the request path, digest, source object, targets, proof, and
  exact apply command
- **AND** it SHALL perform no remote mutation

#### Scenario: apply consumes the same request

- **WHEN** request bytes and all bound coordinates remain current
- **THEN** `ethos publish --receipt ... --apply --authorize` SHALL execute only the request's
  effects
- **AND** it SHALL reject any repository, object, proof, ref, peer, or expected-OID drift

#### Scenario: A retirement receipt shows its deletion

- **WHEN** a request retires peer refs
- **THEN** its apply command carries `--retire`, and `next` reports it as destructive
- **AND** applying a retirement request without `--retire`, or a publication request with it,
  refuses with `remote_publication_receipt_retire_mismatch` before any peer effect

#### Scenario: missing proof is actionable

- **WHEN** the selected local object lacks the required exact proof Attestation
- **THEN** publish and pre-push SHALL report the same proof gap
- **AND** both SHALL identify `ethos prove --execute --expect-head <oid> --json` as the sole
  continuation

#### Scenario: An apply without a receipt selects nothing

- **WHEN** `ethos publish --apply` runs without `--receipt`, with or without `--ref`, `--peer` or
  `--retire`, or the MCP `publish` tool applies without a receipt
- **THEN** it refuses with `command_operation_unmatched:publish` before any observation
- **AND** the probe of the same refs persists the request whose receipt apply is its `next`

### Requirement: Hook runtime inspection exposes one exact repair action

The existing hook runtime and status projections SHALL report installed source
identity, expected source identity, currentness, and one deterministic repair
command without requiring digest archaeology.

#### Scenario: stale runtime is observed in an ETHOS repository family

- **WHEN** the installed runtime identity differs from the accepted ETHOS ref identity
- **THEN** the result reports both source commit/tree pairs and the stale-source gap
- **AND** `next_action` is a complete copyable command bound to the current worktree and accepted source checkout

#### Scenario: stale runtime is observed by a package-only installation

- **WHEN** no ETHOS source checkout supplies the runner
- **THEN** expected identity comes from the invoking wheel's immutable build identity
- **AND** `next_action` repairs the current worktree through the existing `ethos hook install` command

#### Scenario: repair completes

- **WHEN** hook installation post-observes a current runtime
- **THEN** the result reports `verdict=pass` with no repair action
- **AND** status, JSON, and hook inspection consume the same runtime binding rather than deriving separate remedies

### Requirement: Hook installation reports repository-family convergence

`ethos hook install` SHALL project one Git-common activation operation rather than only the
invoking worktree. No installation result SHALL name, as its next step, the operation, root and
request that produced it: a converged installation SHALL continue to the repository's own next
step, and a refused one to another request or to `ethos status`.

#### Scenario: Installation converges linked worktrees

- **WHEN** hook installation succeeds from any linked worktree
- **THEN** JSON reports the effective common hooks path and immutable runtime identity
- **AND** it lists every linked worktree as checked or repaired
- **AND** it lists exact checked, removed, and retained generated paths
- **AND** `next_action` is empty because no further repair is required.

#### Scenario: Installation cannot establish convergence

- **WHEN** a linked worktree or generation consumer cannot be observed exactly
- **THEN** installation returns a non-pass verdict before deleting a generated path
- **AND** `next_action` is the complete root-bound `ethos status` command, whose hook-runtime
  inspection names the repair.

#### Scenario: Activation holds while reclamation is deferred

- **WHEN** the runtime, hooks and state are activated and reclamation cannot finish
- **THEN** the result keeps the activation observation and the gap `hook_runtime_cleanup_deferred`
- **AND** `next_action` is the complete root-bound `ethos status` command, never the installation
- **AND** the status that follows asks for no installation while the runtime stays current.

#### Scenario: Only a state reset repairs the refusal

- **WHEN** an installation that is not an authorized reset refuses for state that only a reset
  repairs
- **THEN** `next_action` is the root-bound `ethos hook install --reset-state --authorize` command.

### Requirement: Public version inspection exposes immutable provenance

ETHOS SHALL provide one public version inspection path whose human and JSON
projections are derived from the same identity result.

#### Scenario: Human version is requested

- **WHEN** a user runs `ethos --version`
- **THEN** ETHOS prints a concise product and distribution identity with the first 12
  characters of the source commit that the JSON projection names
- **AND** it does not serialize a JSON document inside a string.

#### Scenario: Machine version is requested

- **WHEN** an agent runs `ethos --version --json`
- **THEN** stdout is one valid UTF-8 JSON document containing product version,
  distribution version, source commit/tree, wheel SHA256 or explicit absence,
  and runtime digest or explicit absence
- **AND** JSON string escaping is used only where required by JSON syntax.

### Requirement: Command results use one closed semantic envelope

Every public command result SHALL carry one authoritative, self-explanatory
verdict. `pass` SHALL carry no blocker; `unknown` SHALL name missing facts or
evidence; `block` SHALL name a failed condition or adverse diagnostic. A
projection SHALL NOT manufacture a verdict from facts-only data.

#### Scenario: Required facts are unavailable

- **WHEN** a required fact or evidence item is unavailable
- **THEN** the verdict is `unknown` and `required_gaps` names it.

#### Scenario: A condition blocks the operation

- **WHEN** an admitted precondition fails
- **THEN** the verdict is `block` with a named gap or adverse diagnostic.

#### Scenario: Work Lane validation is healthy

- **WHEN** workspace validation passes
- **THEN** `lane status` is `pass`; coordination advisories stay observations.

### Requirement: Current Work Lane authority has one fresh resolver

ETHOS SHALL resolve tracked-write authority from the current worktree, branch
role, invocation actor, and exact four-field Lease. It SHALL read HEAD, tree,
index, changed paths, and official OpenSpec intent as fresh facts. Historical
transition Attestations SHALL provide provenance only and SHALL NOT mint,
revoke, or replace current authority.

#### Scenario: Current binding is exact without historical transition evidence

- **GIVEN** the invocation actor owns a valid Lease for the current Work Lane
- **AND** the current checkout has one valid active official OpenSpec Change
- **WHEN** status, plan, prewrite, or pre-commit resolves authority
- **THEN** every surface projects the same passing Lease and fresh repository facts
- **AND** no carrier, rebind, or historical effect record is required

#### Scenario: Current binding is stale or ambiguous

- **WHEN** the actor, Lease generation, branch role, Git facts, or selected official Change is missing or ambiguous
- **THEN** every consuming surface fails closed with the same first exact reason
- **AND** historical transition evidence cannot override the mismatch

#### Scenario: Historical transition evidence remains provenance

- **WHEN** valid transition Attestations are available
- **THEN** path attribution and effect verification may cite them
- **AND** removing them changes provenance detail only, not a valid current authoring verdict

### Requirement: Current repository decisions have one resolution owner

ETHOS SHALL resolve role, actor, Lease, fresh Git facts, official intent, first
gap and recovery once per operation. Status/plan/prewrite/hooks/prove/archive
SHALL consume that typed authority, gap, next action and Commitment unchanged.
Non-pass SHALL stop downstream work; pass alone authorizes plan compilation.
Effects MAY recheck exact CAS or issuance preconditions, SHALL observe results,
and SHALL NOT reselect intent.

#### Scenario: One missing fact is observed by several surfaces

- **WHEN** status, plan, prewrite, a hook, and prove evaluate the same current repository state
- **THEN** they report the same first machine gap and the same recovery command
- **AND** no surface replaces it with adoption advice, a placeholder, or command-local prose

#### Scenario: A failed current resolution closes downstream planning

- **GIVEN** the shared current resolver returns a non-passing verdict, ordered gaps, one recovery action, and a user-decision fact
- **WHEN** a public operation consumes that resolution
- **THEN** it projects those fields unchanged and terminates before invoking its operation-specific planner, gate runner, or effect
- **AND** a command-local exception mapper cannot replace the failed resolution

#### Scenario: A valid Work Lane has current authority

- **WHEN** the invocation actor owns the lane's valid four-field Lease and the official active Change is resolvable
- **THEN** every consuming surface receives the same passing authority and fresh Git facts
- **AND** no historical carrier, transition Attestation, or command-local binding grants additional authority

#### Scenario: Archive planning reuses the selected intent

- **GIVEN** one archive invocation resolves a completed official Change and its Commitment
- **WHEN** archive readiness and the exact Git-effect plan are compiled
- **THEN** both consume that same current resolution
- **AND** neither rereads OpenSpec governance nor reloads Commitment

#### Scenario: Interrupted archive finalization preserves source identity

- **GIVEN** the worktree contains an exact staged official archive post-image while HEAD still contains the active Change
- **WHEN** the archive operation is resumed
- **THEN** the current resolver compiles intent once from that exact source HEAD
- **AND** the effect plan binds the same Commitment before applying exact CAS

#### Scenario: Archive post-observation does not reselect intent

- **WHEN** the admitted archive Git effect completes
- **THEN** ETHOS re-observes the resulting OpenSpec lifecycle to verify the postcondition
- **AND** that post-observation cannot replace the Commitment already bound into the plan

#### Scenario: Passing resolution freezes plan compilation

- **GIVEN** the shared current resolver returns a passing result
- **WHEN** an operation compiles its deterministic TransitionPlan
- **THEN** the planner consumes the authority, Lease generation, Commitment, scope, and Git facts from that resolution
- **AND** the planner does not reread those mutable inputs or perform a second authority decision

#### Scenario: Repository proof without active intent remains explicit

- **GIVEN** a candidate or accepted root has no active Change and no applicable archive Attestation
- **WHEN** ETHOS resolves current proof input without an explicit Change request
- **THEN** the shared resolver returns a passing repository resolution with no Commitment
- **AND** proof planning consumes that explicit result rather than ignoring an intent-resolution failure

#### Scenario: Attestation issuance rechecks mutable preconditions

- **GIVEN** a plan compiled from one passing frozen resolution
- **WHEN** ETHOS is about to issue the proof Attestation
- **THEN** the issuance owner re-observes exact HEAD, tree, repository identity, Lease generation, and invocation actor
- **AND** it rejects drift without recompiling the plan or selecting different intent

#### Scenario: Work Lane migration uses current policy

- **GIVEN** a Work Lane was created under a historical governance declaration
- **WHEN** ETHOS refreshes it onto an exact current candidate commit
- **THEN** commit grammar and signing policy are compiled from that candidate commit
- **AND** historical policy fields cannot block or authorize the migration
- **AND** branch-role observation ignores retired transition material that it does not own
- **AND** strict ref-mutation admission validates the declared branch-role settings exactly, while the paradigm fixes the role names

### Requirement: Continuation derives from explicit result facts

The schema-version-`3` result SHALL carry `user_decision_required` as an explicit typed fact
selected by the owning resolution. `continuation` SHALL be a pure projection from verdict, the
presence of the sole next action, and that fact. ETHOS SHALL NOT infer an authority boundary by
parsing command text, English phrases, or gap-name suffixes.

#### Scenario: A mutating-looking command is already authorized

- **WHEN** a result exposes an executable next action and explicitly states that no user decision is
  required
- **THEN** `user_decision_required` remains false
- **AND** Continuation is `continue` for a passing result or `blocked` for a non-passing result
- **AND** `next` names the step's write effects and the authorization it needs, so a harness can ask
  before it runs the step

#### Scenario: Human authority is required

- **WHEN** the owning resolution explicitly marks that handoff, authorization, or confirmation is
  required
- **THEN** `user_decision_required` is true
- **AND** Continuation is `await-user` without inspecting the action string or gap spelling
- **AND** `next` is a `decision` with authorization `human`, which carries the argv a person
  approves when the action is one exact ETHOS argv

### Requirement: Result projection preserves diagnostic execution facts

When a command cannot resolve or execute a required tool or projection, the owning resolution SHALL
preserve the exact boundary facts needed to recover, including the attempted binary or route, cwd,
captured stderr of a local tool or projection, and relevant environment projection. A peer
observation's failure SHALL carry its exact command, cwd and exit status without the remote's
stderr. A projection failure SHALL NOT be relabeled as adoption failure or product-test failure.

#### Scenario: Official projection is unavailable from the working tree

- **WHEN** official OpenSpec artifacts exist but the selected projection cannot be read
- **THEN** the result identifies the exact OpenSpec command, cwd, exit status, and stderr
- **AND** the sole next action repairs or completes that projection rather than running
  `ethos adopt`

#### Scenario: A continuation route is unsupported

- **WHEN** a continuation token is sent to the wrong execution route or a capability is unavailable
- **THEN** the structured result distinguishes wrong route, unavailable capability, and provider
  finalization failure
- **AND** it states whether mutation occurred and names the sole safe continuation without replaying
  the mutation

#### Scenario: A local tool keeps its stderr

- **WHEN** a local tool or projection that a command requires fails
- **THEN** the result carries the attempted binary or route, cwd, exit status and the tool's
  captured stderr

#### Scenario: A peer observation omits the remote's stderr

- **WHEN** an observation of a peer's refs fails
- **THEN** the result carries the exact command, cwd and exit status, and none of the remote's
  stderr, which can echo a private host or path

### Requirement: Git signature trust observations are line-ending portable

ETHOS SHALL recognize an otherwise valid Git SSH signature status independent
of whether the host emits LF or CRLF line endings, while malformed or
unsuccessful verification remains untrusted.

#### Scenario: Git emits a valid CRLF signature status

- **WHEN** Git successfully verifies an object and emits the trusted SSH status
  with CRLF line endings
- **THEN** ETHOS records the same principal and fingerprint as for LF output
- **AND** no signature trust gap is reported.

#### Scenario: Verification output is not a valid terminal status

- **WHEN** Git fails verification or the successful output does not contain the
  complete trusted SSH status
- **THEN** ETHOS reports the corresponding typed signature gap
- **AND** does not infer trust from a partial or malformed line.

### Requirement: Package smoke preserves publication failure facts

The installed-package smoke owner SHALL expose the exact publication required
gaps when the expected full-ref transition plan is unavailable.

#### Scenario: Publication planning is blocked

- **WHEN** the installed CLI returns no full-ref compare-and-swap effect or
  reports a publication topology or source gap
- **THEN** package smoke fails with the exact required gaps and command context
- **AND** does not replace them with only a generic unavailable-plan message.

### Requirement: Git trust anchors use native host protection

ETHOS SHALL admit external Git trust anchors only when native host authorization protects the anchor
and parent from untrusted modification. Created anchors SHALL meet the same contract. Failed
establishment SHALL retain the bounded host reason.

#### Scenario: POSIX anchor is owner-protected

- **WHEN** a trust anchor and its parent are not writable by group or other identities under the
  POSIX permission model
- **THEN** ETHOS admits the protection fact
- **AND** preserves the existing signature verification behavior.

#### Scenario: An anchor is writable by another identity

- **WHEN** the anchor or its parent is writable by group or other identities
- **THEN** ETHOS reports `git_object_trust_anchor_unprotected`
- **AND** does not infer protection from successful signature verification alone.

#### Scenario: Protection cannot be established

- **WHEN** the host refuses to restrict a created anchor or its directory
- **THEN** ETHOS fails closed with `git_object_trust_anchor_protection_failed`
- **AND** preserves the host's bounded reason.

### Requirement: Empty changed scope closes without historical intent

When fresh Git observation reports no changed paths, `ethos plan --changed`
SHALL return a successful no-op result without selecting active or archived
OpenSpec intent, compiling proof gates, or applying historical archive scope to
the empty observation.

#### Scenario: Clean repository has no changed-scope work

- **WHEN** `ethos plan --changed --json` runs in a clean governed repository
- **AND** fresh Git observation reports zero changed paths
- **THEN** the result passes with `changed=false` and zero plan nodes
- **AND** the result contains no `proof_archive_scope_stale` gap
- **AND** no active or archived Change is selected as current intent.

#### Scenario: Non-empty changed scope remains governed

- **WHEN** `ethos plan --changed --json` observes one or more changed paths
- **THEN** the current official Change and archive authority rules remain in
  force
- **AND** stale or insufficient archive scope still fails closed.

### Requirement: Lane retirement exposes one receipt-bound recovery route

The `ethos lane retire` command family SHALL expose one public `recover`
operation for every partial linked-lane retirement. The operation MUST accept
an immutable receipt path and digest, return the currently observed effect
progress as structured JSON, and provide exactly one copyable continuation.
It SHALL never require raw Git, direct SQLite mutation, or recreation of a
deleted checkout.

#### Scenario: Partial retirement returns its continuation

- **WHEN** a retirement effect completes but the terminal worktree, ref, and
  Lease postcondition is not reached and the receipt still applies
- **THEN** the command returns a blocking structured result with
  `state=partial_transition`, the immutable receipt identity,
  `completed_effects`, and `remaining_effects`
- **AND** `next_action` is the complete `ethos lane retire recover` command for
  that receipt.

#### Scenario: Accepted advance invalidates the receipt without losing progress

- **WHEN** the accepted head fast-forwards after a retirement receipt was
  derived
- **THEN** no remaining worktree or ref deletion runs under that receipt and
  the command reports `retirement_accepted_coordinate_drift`
- **AND** the persisted and reported progress still names every effect that
  already completed
- **AND** `next_action` is the fresh native admission for the remaining
  carriers derived from the current accepted head, which never recreates the
  deleted checkout.

#### Scenario: Any other accepted move remains carrier drift

- **WHEN** the accepted head is rewritten, rewound, or absent instead of
  fast-forwarded
- **THEN** recovery reports `retirement_operation_state_drift` and recognizes
  no progress from the receipt
- **AND** `next_action` is `ethos lane status` for the repository.

#### Scenario: Reviewed content drift requires a fresh review

- **WHEN** reviewed content no longer matches its receipt before removal, or the
  manifest that the receipt binds is missing or altered
- **THEN** nothing is removed and `next_action` is a fresh content review for
  the same target instead of `recover`.

#### Scenario: Recovery is dry-run before apply

- **WHEN** `ethos lane retire recover` is invoked without `--apply`
- **THEN** it performs only receipt validation and fresh observation
- **AND** it reports the exact remaining effects and the authorized apply
  command without changing Git, worktree, Lease, or progress state.

#### Scenario: Recovery execution is structured and idempotent

- **WHEN** recovery is authorized and applied one or more times
- **THEN** every invocation returns structured JSON without a traceback
- **AND** terminal state is either newly applied or recognized from the same
  immutable request.

### Requirement: Commit policy has one executable admission surface

ETHOS SHALL expose one JSON-composable commit-range admission command under the
existing hook command namespace. The command SHALL accept explicit named target,
proposed-head, remote-head, remote, and optional trusted-baseline coordinates and
SHALL return the exact range, policy projection, checked commit count, violations,
stable gaps, and one next action without performing a mutation.

#### Scenario: A local or hosted transport requests range admission

- **WHEN** `ethos hook commit-range` receives complete readable coordinates
- **THEN** it invokes the same repository range and commit-policy owner used by
  pre-push
- **AND** its JSON verdict is independent of GitHub, GitLab, or shell syntax.

#### Scenario: Coordinates are stale or incomplete

- **WHEN** an endpoint, baseline, committed policy, or introduced range cannot
  be read exactly
- **THEN** the command fails closed with the failing coordinate and stable gap
- **AND** it does not infer a replacement revision or inspect all history.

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

### Requirement: Commit-policy enforcement capability is discoverable

Repository status SHALL report whether the installed `commit-msg` and
`pre-push` transports are exact current launchers for the selected immutable
runtime and whether the commit trust anchor is configured.

#### Scenario: Required transport is missing or stale

- **WHEN** either launcher is absent, modified, or bound to a stale runtime
  generation
- **THEN** status identifies the unavailable enforcement boundary
- **AND** it returns the existing exact `ethos hook install --root <root> --json`
  repair command rather than asking the adopter to inspect source.

#### Scenario: A new transport exists only in an unaccepted Change

- **WHEN** the selected immutable runtime exactly matches accepted Git truth but
  the invoking Work Lane contains a newer commit-policy execution capability
- **THEN** status keeps the accepted runtime current and reports the newer
  capability as `pending_acceptance`
- **AND** it does not instruct the older accepted runtime to install a launcher
  or command that package does not contain.

#### Scenario: Accepted source requires a newer runtime

- **WHEN** accepted Git truth advances to source whose commit-policy execution
  capability is newer than the selected immutable runtime
- **THEN** status reports the selected runtime stale
- **AND** its repair action invokes the new accepted package rather than asking
  the superseded runtime to manufacture unknown semantics.

#### Scenario: Policy is not declared

- **WHEN** a governed repository has no `[commit_policy]` declaration
- **THEN** status still requires both launchers and a configured commit trust
  anchor, because the paradigm's commit policy applies
- **AND** a repository that ETHOS does not govern reports the capability as not
  governed without adding a gap.

### Requirement: Reader Observation Completion

ETHOS readers SHALL select continuation from actual pending operations and
unobserved facts. A complete passing observation with neither SHALL have an
empty next action and continuation done. Reader completion SHALL NOT assert
completion of the repository, external delivery or unrelated work.

#### Scenario: Passive accepted checkout has no pending operation

- **WHEN** accepted and candidate coordinates agree and no blocking gap or
  unobserved coordination detail remains
- **THEN** status and lane status return an empty next action and continuation done
- **AND** they do not require a new Change or store observation progress

#### Scenario: Coordination detail is expanded once

- **WHEN** compact status has foreign or unbound lanes requiring detail
- **THEN** it may select the existing lane-status reader
- **AND** complete lane status preserves the coordination facts without selecting itself
- **AND** observation does not authorize writing or retiring foreign content

#### Scenario: Accepted candidate still needs closeout

- **WHEN** a candidate is a distinct admissible successor of accepted HEAD
- **THEN** both readers reuse the same exact closeout derivation
- **AND** they do not replace that operation with done or a re-observation loop

#### Scenario: A necessary input is blocked or unavailable

- **WHEN** current authority, topology or scope cannot admit progress
- **THEN** the existing blocking or unknown verdict and its cause are preserved
- **AND** the absence of a next action does not turn that result into done

### Requirement: Source-complete intent context

ETHOS SHALL preserve every unique official context document's repository path,
exact content and content digest in its transient planning projection. It SHALL
report missing, unreadable, invalid or escaping sources instead of silently
omitting them. Native Markdown syntax SHALL determine auxiliary section views.

#### Scenario: Equivalent official Markdown preserves constraints

- **WHEN** non-goals or open questions use bullet, ordered, wrapped or paragraph forms
- **THEN** the context retains their complete text and exact source content
- **AND** fenced headings do not create real sections and peer headings end sections

#### Scenario: An observed source cannot be consumed

- **WHEN** the official context names an unavailable, invalid or escaping source
- **THEN** the result identifies that source gap and does not claim complete context
- **AND** source observation does not authorize reading outside the repository

#### Scenario: Duplicate paths do not create duplicate evidence

- **WHEN** multiple official artifact roles refer to the same document
- **THEN** the document is read once and represented once in deterministic path order
- **AND** its repeated reference does not imply independent supporting evidence

### Requirement: Structural compilation does not certify interpretation

ETHOS SHALL distinguish source preservation and structural compilation from
acceptance of an interpretation, sufficient verification, admitted effects and
achieved user outcomes. The repository handoff procedure SHALL require relevant
source constraints to be retained, explicitly excluded by an authorized decision
or marked unresolved before claiming intent alignment; that procedure is an agent method
that the kernel neither enforces nor attests.

#### Scenario: The zero-winner requirement is mistranslated

- **WHEN** the source permits all candidates to be dropped with useful results preserved
- **AND** a candidate interpretation requires exactly one winner
- **THEN** both original constraint and candidate interpretation remain available for review
- **AND** successful parsing or compilation does not certify that interpretation
- **AND** an Agent following the handoff procedure rejects the added winner obligation

#### Scenario: Cooperation and dropping do not imply destruction

- **WHEN** compatible contributions are combined or no competing candidate is selected
- **THEN** the accepted intent may select multiple cooperative contributions or zero competing
  winners
- **AND** dropping integration does not authorize loss of useful conclusions or unique results

### Requirement: Accepted signature repair command

ETHOS SHALL expose bounded repair of explicitly selected incorrect commit identity or signature
with `--corrections`; the readiness, apply and rollback of a rebuild of every declared ref's
history with `--rebuild <record>`; and a keyless `--census`. Readiness is effect-free. Authorized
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

#### Scenario: A repair names its corrections

- **WHEN** a request gives neither `--corrections`, `--rebuild` nor `--census`
- **THEN** it refuses before it reads a commit, and names the correction that re-signs one commit

#### Scenario: A rebuild applies and rolls back by its own operations

- **WHEN** an operator adds `--apply --authorize --expect-head <old> --backup <bundle> --key-stdin`
  to `--rebuild <record>`, or `--rollback` with `--apply --authorize --expect-head <rebuilt>`
- **THEN** it selects `lane.repair-signature.rebuild.apply` or
  `lane.repair-signature.rollback.apply`, each destructive under `authorize`
- **AND** `--rollback` without `--apply` selects `lane.repair-signature.rollback.preview`, which
  reads the peers and writes nothing
- **AND** `--key-stdin` or `--backup` beside `--rollback` refuses with
  `command_field_refused:<field>`

### Requirement: Exact ref update observation is host independent

ETHOS SHALL expose read-only ref-update admission using target ref, proposed
object, previous object, remote and an explicit trusted baseline when required.
The shared owner SHALL report target role, exact introduced range and OpenSpec
tree obligations without requiring a Work Lane Lease or changing repository or
remote state. Observation SHALL not claim repository proof or mutation authority.

#### Scenario: Detached CI observes an unfinished review snapshot

- **WHEN** CI has a detached signed object with active Change artifacts and an explicit review target
- **THEN** the command applies the review obligations from exact Git inputs
- **AND** a missing local Work Lane or Lease does not prevent the observation
- **AND** local refs, files, coordination and remote refs remain unchanged

#### Scenario: The same object targets accepted truth

- **WHEN** the proposed tree has active Change artifacts and the target is accepted or release
- **THEN** the command reports the exact unarchived intent obligation
- **AND** checkout detachment cannot hide or weaken that target role

#### Scenario: Required coordinates cannot be established

- **WHEN** a required prior object, proposed object or new-ref baseline is unavailable
- **THEN** observation returns a non-passing machine result naming the missing coordinate
- **AND** it does not substitute host HEAD, branch spelling or a new intent carrier

#### Scenario: Proposed policy attempts to rename the destination role

- **WHEN** proposed policy changes the role of a destination protected by the observed prior policy
- **THEN** the prior destination obligation still applies
- **AND** a candidate declaration cannot certify its own weaker classification

#### Scenario: Missing facts and known violations coexist

- **WHEN** required intent observation is unavailable
- **THEN** the result remains UNKNOWN with exact missing facts and a read-only diagnostic
- **AND** an independent known destination violation still yields BLOCK
- **AND** neither result authorizes a repository or remote effect

### Requirement: Archive validation failures carry the native issues

When official strict validation rejects the archive postimage, `ethos lane
archive-change` SHALL report each blocking native issue of every rejected item
as a diagnostic with its item, severity, path and message, so the failure is
diagnosable without repeating the archive. Its preview SHALL simulate the
archive and validate the merged specs strictly before it reports readiness.

#### Scenario: Merged canonical spec fails strict validation

- **WHEN** the archive merge leaves a canonical spec that strict validation
  rejects
- **THEN** the result blocks with `openspec_validation_failed:spec:<capability>`
  and compensates the archive effect as before
- **AND** its diagnostics name the rejected item and the native issue level,
  path and message
- **AND** the repair continuation and required gaps are unchanged.

#### Scenario: Validation output is unreadable

- **WHEN** the official validation output cannot be read
- **THEN** the result carries no invented diagnostics and keeps its existing
  unreadable gap.

#### Scenario: Preview refuses an archive that validation would reject

- **WHEN** the archive merge of the selected Change would leave a requirement
  that strict validation rejects
- **THEN** the preview blocks with the gap the proof's archive readiness
  reports, `openspec_archived_requirement_invalid:<change>:<capability>:<requirement>`
- **AND** it makes no archive effect.

### Requirement: Work Lane refresh is admitted before it rewrites

`ethos lane refresh-base` SHALL check that this repository's write admission
is armed before any rebase or ref effect that would change the lane, and SHALL
report the native failure evidence of any refused refresh effect.

#### Scenario: Write admission is not armed

- **WHEN** a lane needs a refresh and the hook runtime binding reports
  required gaps
- **THEN** the refresh blocks with those gaps before rebasing or moving refs
- **AND** its continuation is the binding's own next action.

#### Scenario: A refresh effect is refused

- **WHEN** the native ref transaction or attachment of a refresh is refused
- **THEN** the result keeps its existing gaps and restoration attempt
- **AND** it carries the native process failure evidence, including the
  rejecting command's stderr and post-observation.

### Requirement: Refused and interrupted refreshes restore their Work Lane

`ethos lane refresh-base` SHALL return a lane whose rewritten head was refused to its original head with its branch attached, and SHALL restore a lane left detached by an interrupted refresh from that lane's pending refresh record.

#### Scenario: A refresh effect is refused after the rebase

- **WHEN** replay validation or the lane ref update of a refresh is refused
- **THEN** the lane's HEAD, index and worktree return to the original head
- **AND** the lane branch is attached again.

#### Scenario: A refresh was interrupted after the rebase

- **WHEN** a lane is detached with no applied refresh effect and its pending record names a branch that still holds the recorded head
- **THEN** `refresh-base --apply` restores the lane to that head with its branch attached and reports `base_restored`
- **AND** its next action is the exact refresh of the restored head.

#### Scenario: The pending record does not match

- **WHEN** the lane is dirty, a rebase is unfinished or the branch no longer holds the recorded head
- **THEN** the refresh blocks without moving the worktree.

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

### Requirement: Formation is an explicit adoption request

The existing `ethos adopt` command SHALL expose a distinct `--create` request
for an absent target. CLI, SDK and MCP SHALL consume one typed formation result;
the default existing-repository adoption contract SHALL remain unchanged.

#### Scenario: A caller previews a new repository

- **WHEN** a caller selects `--create`, a target, a starter and a project purpose
- **THEN** the result reports exact candidate inputs, paths, hashes, conflicts and one review action
- **AND** no target repository or Git ref is created by preview.

#### Scenario: A caller requests creation

- **WHEN** an exact preview is applied with authorization and its plan digest
- **THEN** all transports invoke the same formation owner and return the same verdict, gaps and
  continuation
- **AND** no Agent-specific command or presentation parser grants effect authority.

#### Scenario: A caller omits creation

- **WHEN** `ethos adopt` is used without `--create` on an existing repository
- **THEN** it retains exact-HEAD-bound minimal adoption and does not write a project scaffold.

#### Scenario: A caller previews starter evolution

- **WHEN** CLI, SDK or MCP selects `adopt --evolve-starter` on a formed repository
- **THEN** the same owner checks recorded starter provenance and returns a reviewable
  old/current/new proposal with exact changed paths or a typed refusal
- **AND** preview changes no project files or refs; `--apply` cannot use generator provenance as
  repository write authority.

#### Scenario: MCP binds an absent formation target

- **WHEN** an MCP host explicitly selects `mcp --create-target --root` for an absent destination
- **THEN** its adopt tool consumes the same typed formation plan as CLI and SDK, while default MCP
  binding still requires an existing root
- **AND** the requested root and actor remain bound across calls; parent retargeting, root overrides
  and an existing target cannot redirect creation.

#### Scenario: A Git root has no accepted commit

- **WHEN** status or candidate bootstrap observes an unborn accepted branch
- **THEN** it reports the missing accepted HEAD and a first-commit recovery action without creating
  a candidate ref or emitting a traceback.

#### Scenario: A preview and its apply spell one destination differently

- **WHEN** a formation preview names its destination through a symlinked parent and the apply names
  the canonical path that the preview reported, or the reverse
- **THEN** both bind one plan digest, which names the canonical destination and the parent
  directory's identity, not the caller's spelling
- **AND** a parent retargeted between preview and apply still refuses the apply.

### Requirement: Application operations have transport-independent meaning

CLI, SDK and MCP SHALL invoke the same typed application operations for status, planning, adoption,
integration and publication, selected through one catalog selection that refuses the same requests
alike. Transport adapters SHALL NOT parse CLI output, duplicate verdict rules or own repository
lifecycle state. Requests SHALL bind an explicit repository; results SHALL retain the existing
verdict, gaps, continuation and evidence boundaries.

#### Scenario: One observation is consumed through different transports

- **WHEN** CLI, SDK and MCP observe the same repository facts
- **THEN** their application verdict, gaps and continuation agree
- **AND** SDK invocation does not write stdout or change the process working directory

#### Scenario: A native capability fails after transport initialization

- **WHEN** a supported application operation cannot resolve a required native executable
- **THEN** CLI, SDK and MCP preserve the same typed blocking reason and root-bound failure evidence
- **AND** restoring that capability allows the same MCP instance to observe again
- **AND** transport adapters do not substitute generic protocol errors for known application
  failures

#### Scenario: A native Git observation times out

- **WHEN** a supported application operation receives a native Git observation timeout
- **THEN** its result is UNKNOWN with the original process evidence and an observation next action
- **AND** it does not claim a known repository state or authorize mutation replay

#### Scenario: Planning is consumed outside the CLI

- **WHEN** SDK or bound MCP clients request changed-scope or explicitly selected planning
- **THEN** they use the same current intent resolution, authority, gates and continuation as the CLI
- **AND** result composition does not import a CLI handler, write stdout or change the caller
  working directory

#### Scenario: An operation encounters an invalid-profile failure

- **WHEN** the repository profile owner rejects an operation's configuration
- **THEN** CLI, SDK and MCP retain the same blocking result and recovery guidance
- **AND** a transport does not replace the known failure with a generic protocol error
- **AND** adoption's authored-content conflicts retain their distinct operation-specific meaning

#### Scenario: Integration is consumed outside the CLI

- **WHEN** a bound SDK or MCP caller previews or applies integration
- **THEN** it invokes the same candidate, accepted or release operation as the CLI
- **AND** stale coordinates, missing authorization and required control verification retain their
  native refusal
- **AND** successful effects retain exact CAS and post-observation evidence without CLI rendering

#### Scenario: A client observes or retries completed accepted closeout

- **WHEN** the accepted and candidate refs, any required release mirror and their affected worktrees
  already satisfy closeout
- **THEN** preview and authorized retry report the same original effect identity through the
  existing Attestation owner, without creating another ref effect
- **AND** aligned bootstrap refs without an effect record remain an unattested no-op, not fabricated
  proof of an earlier transition
- **AND** ambiguous evidence or dirty affected worktrees cannot become successful recovery; current
  authorization and coordinate admission still apply

#### Scenario: Publication is consumed outside the CLI

- **WHEN** CLI, SDK or a bound MCP client previews or applies an exact publication receipt
- **THEN** all transports invoke the same publication application operation and native effect owners
- **AND** missing authorization, stale inputs and unknown observations retain their original refusal
- **AND** confirmed peer effects and independently admitted local retirement remain distinct
- **AND** direct SDK use does not write stdout or change the process working directory

#### Scenario: A request selects no catalog entry

- **WHEN** a CLI, SDK or MCP request's selectors match no root catalog entry, or it sets a field
  that its entry refuses
- **THEN** every transport returns the same `command_operation_unmatched` or `command_field_refused`
  result and executes nothing

### Requirement: Installed MCP has bounded repository authority

The installed product SHALL expose stdio MCP through FastMCP over the official SDK. Server
startup SHALL bind its repository and process actor. Tool arguments SHALL NOT
replace that binding or grant authority. Each mutation SHALL retain fresh
existing admission, exact request checks and failure recovery.

#### Scenario: A client attempts a different root or actor

- **WHEN** a tool request supplies undeclared root or actor fields
- **THEN** the request is rejected before application execution
- **AND** the other repository and process actor remain unchanged

#### Scenario: Adoption lacks current authorization

- **WHEN** a client requests adoption without required confirmation or exact HEAD
- **THEN** the shared application returns the existing blocking reasons
- **AND** no adoption binding is written

### Requirement: MCP execution reports its actual effect boundary

MCP SHALL expose discoverable input/output schemas and separate protocol output
from diagnostics. Cancellation or timeout SHALL NOT be reported as completed
cleanup while owned work can still mutate. Unknown results SHALL retain recovery
information rather than trigger an automatic repeated effect.

#### Scenario: A request is cancelled during native work

- **WHEN** a client cancels an executing request
- **THEN** owned execution is drained or its unresolved effect is reported as unknown
- **AND** a retry reobserves the existing effect instead of assuming no mutation occurred

#### Scenario: A real client reconnects

- **WHEN** the official client initializes, discovers tools, calls and reconnects
- **THEN** protocol negotiation and structured results work outside the source checkout
- **AND** repository truth survives without an MCP task database

#### Scenario: A native prerequisite prevents MCP startup

- **WHEN** the installed console or module entry cannot establish its native execution boundary
- **THEN** startup exits unsuccessfully without writing diagnostics to protocol stdout
- **AND** stderr preserves the failure and recovery guidance without a traceback
- **AND** the console dispatcher preserves the same native failure evidence as direct invocation

### Requirement: Adoption continuation preserves request meaning

The shared adoption operation SHALL select one root-bound continuation from the actual request,
binding plan and outcome; after an apply that wrote the release's pin, that continuation SHALL be
`mise --cd <root> lock` with the adopted root, so that the caller's working directory does not
select the configuration it locks. Preview SHALL require review before mutation; conflicts and
stale input SHALL NOT appear as applied readiness. The planner SHALL NOT own a competing public
next action.

#### Scenario: Preview or blocked adoption is consumed by another client

- **WHEN** a client receives a preview, conflict or denied adoption result
- **THEN** the result preserves its review or recovery requirement and exact root
- **AND** it does not direct the client to status as though adoption had succeeded

#### Scenario: Adoption succeeds outside the target working directory

- **WHEN** an authorized exact adoption applies successfully
- **THEN** the next observation explicitly selects the adopted repository
- **AND** the caller working directory does not change that selection

#### Scenario: An applied adoption wrote the release's pin

- **WHEN** an authorized exact adoption applies and writes the Mise configuration
- **THEN** the next action is exactly `mise --cd <root> lock`, where `<root>` is the adopted root
- **AND** an applied adoption that kept the Mise configuration continues with status

### Requirement: Installed context enables portable Agent continuation

Installed CLI, SDK, MCP and Skills SHALL expose coherent product identity,
repository context, applicable capabilities and current continuation. Guidance
SHALL reference native intent and policy owners and preserve authored content.
No specific Agent, model or ETHOS checkout SHALL be required.

#### Scenario: A new client takes over an admitted repository

- **WHEN** a fresh client uses only the installed product and target repository
- **THEN** it can discover intent, constraints, capabilities and the next safe action
- **AND** this acceptance is distinct from schema validation or a scripted --help check

### Requirement: Native command declarations are not execution references

Exact patch admission SHALL distinguish adding a native command declaration
from consuming a command. A declaration SHALL remain subject to current
ownership, imports, effects and intent checks. It SHALL NOT grant baseline
authority to execute newly declared commands in the same candidate.

#### Scenario: A transport declares a new command

- **WHEN** an owned Change adds a valid native command using admitted dependencies
- **THEN** declaration alone is not rejected as an undeclared command invocation
- **AND** an unadmitted import or executable in its body remains blocked

#### Scenario: A candidate also consumes the new command

- **WHEN** a patch declares a command and introduces a consumer requiring prior authority
- **THEN** the new declaration does not silently expand the trusted baseline
- **AND** the consumer remains blocked until its declaration is admitted

### Requirement: A focused proof names the proof that meets the quality floor

A focused proof that selects a code-correctness gate SHALL keep every axis of the repository's code
correctness map. When its only refusals are unproven axes that it did not select, its next action
SHALL be `ethos prove --execute --json`.

#### Scenario: One axis of a multi-axis map is selected

- **WHEN** `ethos prove --execute --gate <gate-id> --json` selects the gate of one axis of a code
  correctness map that maps several
- **THEN** the proof refuses with `quality_obligation_unproven:<axis>` for each unselected axis
- **AND** its next action is `ethos prove --execute --json`

### Requirement: Status names the holder's Lease

The status result SHALL name the current Work Lane's Lease generation, expiry and remaining time in its inline summary, also when its detail moves to an artifact. With less than two hours left, status SHALL name the renewal preview as its next action after any repair of its runtime, commit policy or authority, and the resumption preview once the Lease has expired.

#### Scenario: The status detail moves to an artifact

- **WHEN** a holder's status result exceeds its payload budget
- **THEN** its inline summary still names the Lease generation, expiry and remaining time

#### Scenario: The Lease is close to expiry

- **WHEN** less than two hours of the current Work Lane's Lease remain
- **THEN** status names the renewal preview as its next action
- **AND** once the Lease has expired, it names the resumption preview instead

### Requirement: A Lease renewal previews from the current Lease

Lease renewal and resumption without coordinates SHALL preview from the current Work Lane's Lease and name the exact apply command. An apply SHALL bind the lane ref, holder ref, generation and expiry, and SHALL refuse without them.

#### Scenario: A renewal without coordinates

- **WHEN** the holder previews a renewal without Lease coordinates
- **THEN** the preview plans the exact operation on the current Lease
- **AND** it names the apply command with lane ref, holder ref, generation and expiry
- **AND** an apply without those coordinates refuses with `lease_coordinates_required`

### Requirement: The structured next step derives from the exact rendered argv

ETHOS SHALL derive `next` only from the exact ETHOS argv that `next_action` renders, by a lossless
split and join, and SHALL take its effects, authorization and destructiveness only from the catalog
operation that argv selects; an argv that selects none SHALL be `opaque` and destructive and need a
person. Prose or a template SHALL stay an instruction without an argv. Every reader SHALL re-derive
`next`, keep only the `inputs` of a carried one and check the rest only for shape.

#### Scenario: A rendered command becomes a structured step

- **WHEN** a result's `next_action` is one exact ETHOS argv
- **THEN** `next` carries that argv, its effects, its authorization and the values its flags bind

#### Scenario: Prose stays an instruction

- **WHEN** a result's `next_action` is prose, a template with a placeholder, or another tool's
  command
- **THEN** `next` is an `instruction` with no argv

#### Scenario: A reader never trusts a carried step

- **WHEN** a reader validates a payload whose `next` differs from its own derivation
- **THEN** it keeps its own derivation and the carried `inputs`, and refuses the payload only when
  the carried `next` is malformed

#### Scenario: A deleting argv is destructive

- **WHEN** `next_action` selects the deletion of something the command does not recreate, such as a
  retirement apply, a `publish --retire` apply, `attestation release` or a `land --retag` apply
- **THEN** `next.destructive` is true

#### Scenario: An opaque step needs a person

- **WHEN** `next_action` is `ethos host run` or `ethos mcp`, whose argv cannot bound what it runs
- **THEN** `next` reports the `opaque` effect, `destructive` true and authorization `human`

#### Scenario: A root argv selects no operation

- **WHEN** `next_action` is a root argv whose flags select no catalog operation, or set a field its
  operation does not take
- **THEN** `next` reports the `opaque` effect, `destructive` true, authorization `human` and an
  empty `form`

#### Scenario: Any other argv selects no operation

- **WHEN** `next_action` is a `lane`, `hook`, `attestation` or `host` argv whose path or flags
  select no catalog operation, or an ETHOS argv whose words name no catalog command, such as a
  retired command
- **THEN** `next` reports the `opaque` effect, `destructive` true, authorization `human` and an
  empty `form`

#### Scenario: Hook admission keeps its readers

- **WHEN** hook admission classifies an ETHOS argv
- **THEN** only `status` and `plan` without a mutating token are read-only, whatever `next` reports
  for the same argv

### Requirement: Readers of another ETHOS process read its result in full

An ETHOS operation that runs another ETHOS process and reads its JSON result SHALL first expand a
bounded result through its digest-bound detail before it reads any field that the bound may move or
shorten. Expansion SHALL return the result as its producer wrote it.

#### Scenario: A bounded predecessor result is read in full

- **WHEN** landing's predecessor policy probe receives a bounded result from the installed runtime
- **THEN** it reads the proof plan and the gaps from the detail that the bound names
- **AND** a detail that is missing or disagrees with the bound blocks with
  `predecessor_policy_probe_invalid`

#### Scenario: Another build's result stays readable

- **WHEN** the detail holds a result that the reader's own result model would refuse
- **THEN** expansion still returns it, bound by its digest, its size and every field the bound
  keeps
- **AND** a reader that needs its own model validates the expanded result itself

### Requirement: An explicit Change binds one invocation

`ethos status`, `plan`, `prove`, `land` and `lane prewrite` SHALL accept `--change <id>`, and the
MCP `status`, `plan` and `land` tools SHALL accept `change`. An explicit Change SHALL take
precedence over the inherited `ETHOS_CHANGE` for every reader of the invocation and every child
process it starts, and SHALL NOT outlive the invocation.

#### Scenario: An explicit Change wins over the environment

- **GIVEN** a Work Lane with two active Changes and `ETHOS_CHANGE` naming one of them
- **WHEN** `lane prewrite`, `status` or `land` runs with `--change` naming the other
- **THEN** the command acts on the explicitly selected Change
- **AND** a child process of the invocation observes the same Change

#### Scenario: The selection ends with its invocation

- **WHEN** an invocation with an explicit Change returns or fails
- **THEN** the inherited `ETHOS_CHANGE`, or its absence, is restored
- **AND** the next MCP call without `change` observes no earlier selection

### Requirement: The application package owns every shared operation

The status, planning, adoption, proof, integration and publication operations SHALL live in
`ethos.application`, select their catalog operation before they run and return typed results without
rendering them. The surfaces and `ethos.cli` SHALL NOT add imports of `domain`, `adapters`,
`repository`, `normalization` or `assistants`, and `domain` SHALL NOT add imports of `adapters`; the
import contracts list the remaining edges.

#### Scenario: Proof is reached as an application operation

- **WHEN** a caller invokes `prove_repository` with a repository and a proof request
- **THEN** its verdict, state, gaps and continuation equal those that `ethos prove --json` reports
  for the same request
- **AND** the call writes no stdout and raises no `SystemExit`
- **AND** a request that selects no proof operation returns the same refusal as `ethos prove --json`

#### Scenario: A surface adds an import of a lower layer

- **WHEN** a surface module imports `ethos.adapters`, `ethos.domain` or `ethos.repository` along an
  edge that the import contracts do not list
- **THEN** the import-boundaries gate fails

#### Scenario: A listed import is removed

- **WHEN** an edge that the import contracts list no longer exists
- **THEN** the import-boundaries gate fails until the list drops it

### Requirement: Lane redaction writes peer markers only in effective record roots

`ethos lane redact private-addresses` SHALL preview without a key and print no value. Its apply,
with `--key-stdin`, `--authorize` and the lane head, SHALL write markers and numbers only in the
effective record roots of the working tree, under prewrite and the Lease. Its verify SHALL re-derive
every marker and number from the base revision and record `redaction:private-peer` on a pass.

#### Scenario: The preview names occurrences, not values

- **WHEN** the tracked tree holds fed literals inside and outside the effective record roots
- **THEN** the preview lists each one's file, line, form and root membership and counts those
  outside, and prints no host, port, path or ID

#### Scenario: An apply refuses what it cannot replace

- **WHEN** the lane head moved, or an occurrence is `manual`, such as an unfed path after a fed host
- **THEN** the apply refuses and writes nothing

#### Scenario: A redacted record keeps its digests

- **WHEN** the apply redacts a file whose SHA-256 a record in the same commit holds
- **THEN** the record holds the redacted file's digest

#### Scenario: Verify records the redaction

- **WHEN** every marker and number of the head re-derives from the base with the key
- **THEN** `redaction:private-peer` records base, head, roots, count and the key generation
- **AND** a key of another generation refuses with `redaction_key_generation_changed` unless
  `--rotate` is given

### Requirement: Lane redaction answers unknown without a known feed

When the feed that the clone can know is incomplete, every mode of
`ethos lane redact private-addresses` SHALL answer `unknown` with the feed's gaps before it
validates or uses a key. The preview SHALL still list what it reads, and the apply and the verify
SHALL write nothing and record nothing.

#### Scenario: The feed is not known

- **WHEN** the publication declaration is invalid, a declared peer's remote holds no URL, or
  nothing is fed
- **THEN** the preview, the apply and the verify answer `unknown` with the declaration's gaps,
  with `peer_identity_feed_unreadable:<remote>` or with `peer_identity_feed_empty`
- **AND** the apply writes nothing and the verify records no `redaction:private-peer`

### Requirement: Group commands are catalog operations

Every `lane`, `hook`, `attestation`, `host` and `forge` leaf SHALL be a catalog entry selected by
its command path and flags, with a kernel half in `ethos.contracts.operations` and an application
half in `ethos.application`; the surfaces SHALL hold no leaf body. `ethos mcp` SHALL remain a
transport launcher outside the catalog.

#### Scenario: A group request names a field its operation does not take

- **WHEN** a group leaf is run with a field outside its selected mode, such as `--authorize`
  without `--apply`
- **THEN** it runs nothing and exits 2 with `command_field_refused:<field>`
- **AND** a check that owns a body gap code, such as the retirement receipt, keeps that code

#### Scenario: A usage error names the full path

- **WHEN** a group leaf is run with a required field omitted
- **THEN** it exits 2 with `command_usage_invalid:<command path>` and a payload `command` equal to
  that path

#### Scenario: Help lists the catalog

- **WHEN** `ethos <path> --help` or `ethos <group> --help --json` is rendered
- **THEN** it prints that command's part of the catalog, or the group's own commands in full and
  its nested groups by name and help, within the declared help payload budget
- **AND** bare `ethos --help` lists no hidden group

#### Scenario: Host run exits with its child

- **WHEN** `ethos host run -- <command>` runs a command that the host admits
- **THEN** the entry's `process` exit makes the CLI exit with the child's status and print no frame
- **AND** an admission gap is emitted as a result like any other

#### Scenario: Host status is a read

- **WHEN** `ethos host status --json` runs
- **THEN** it selects `host.status`, whose only effect is `read`
- **AND** it exits 0 on every verdict

### Requirement: A next step names the values that only the agent chooses

A result's `next` MAY carry `inputs`: one entry for each value that only the agent can choose, with
its `name`, its `flag` and its `description`, each a string. `inputs` SHALL be absent when it is
empty. Every reader SHALL accept it and expose it unchanged, and it SHALL grant nothing. A producer
SHALL name only a flag that selects no operation. The reader of a new `next` member SHALL ship one
release before the first producer of that member.

#### Scenario: A reader keeps the inputs that a step carries

- **WHEN** a reader validates a result whose `next` carries `inputs`
- **THEN** the result that it exposes carries the same entries in the same order
- **AND** the step's kind, argv, effects, destructiveness and authorization are the reader's own
  derivation, whatever the carried step says

#### Scenario: A step without a value to choose keeps its bytes

- **WHEN** a result's next step has no value for the agent to choose
- **THEN** `next` has no `inputs` member
- **AND** the result serializes as it did before readers accepted the member

#### Scenario: A malformed entry refuses the payload

- **WHEN** an entry of a carried `inputs` lacks one of the three members, adds another or holds a
  value that is not a string
- **THEN** the reader refuses the payload

#### Scenario: No command emits inputs in the release that first reads them

- **WHEN** any command of the first release whose readers accept `inputs` returns a result
- **THEN** its `next` carries no `inputs`

#### Scenario: The first producer names the actor

- **WHEN** a command of the release after the first reader returns a result that lacks an actor
- **THEN** its `next` carries one input, whose flag is `--actor`
- **AND** no request of the catalog has a field of that name, so the flag selects no operation
- **AND** the reader of the release before reads that result and keeps the input

### Requirement: Process exits follow one declared table

The kernel SHALL declare every process exit the command plane uses as one table of exit kinds
with their numbers: `pass` 0, `blocked` 1, `usage` 2, `undelivered` 3, `process` carrying the
child's status, and `refused` 125 reserved for a refusal apart from the child's failure. A CLI
exit SHALL read its number from the table by kind, and `ethos --help --json` SHALL print the table
with each row's number, meaning and reservation.

#### Scenario: Help prints the exit table

- **WHEN** `ethos --help --json` runs
- **THEN** `data.exits` lists every kind with its status, meaning and reserved flag
- **AND** `refused` carries 125 with `reserved` true

#### Scenario: A usage refusal exits by the table

- **WHEN** a request does not parse
- **THEN** the process exits 2, read from the `usage` row rather than a literal

### Requirement: CI commit trust has one released binding operation

`ethos hook bind-trust` SHALL bind the commit trust that a job's operator supplies to the checkout's
local `gpg.ssh.allowedSignersFile`: a protected file outside the checkout, named by `--anchor` or
`ETHOS_COMMIT_TRUST_ANCHOR`, or the public material in `ETHOS_COMMIT_ALLOWED_SIGNERS`. It SHALL
preview by default, write only with `--apply`, read the setting back, and SHALL NOT create a key,
change an identity or take trust from the candidate.

#### Scenario: A preview names the anchor and writes nothing

- **WHEN** `ethos hook bind-trust --anchor <path> --json` names a protected file outside the
  checkout
- **THEN** the result names that file, and its next step is the apply request
- **AND** no Git configuration and no file is written

#### Scenario: An apply binds the one supplied input

- **WHEN** `ethos hook bind-trust --apply` runs with exactly one input
- **THEN** the local `gpg.ssh.allowedSignersFile` names the validated anchor, which the operation
  reads back, and no other setting changes
- **AND** supplied material is bound from a new temporary file that only the current identity and
  the host's administrators can write

#### Scenario: More than one input is ambiguous

- **WHEN** more than one of `--anchor`, `ETHOS_COMMIT_TRUST_ANCHOR` and
  `ETHOS_COMMIT_ALLOWED_SIGNERS` is supplied
- **THEN** the operation refuses with `ci_commit_trust_inputs_ambiguous` and binds nothing

#### Scenario: No input is supplied

- **WHEN** no input is supplied
- **THEN** the operation passes with the state `unbound` and binds nothing
- **AND** commit verification still refuses a missing required anchor

#### Scenario: An input or its binding is refused

- **WHEN** the anchor is missing, relative, inside the checkout or writable by an untrusted
  identity, the material is blank, or the read-back does not name the anchor
- **THEN** the operation refuses with the anchor's own gap, `ci_commit_trust_material_missing` or
  `ci_commit_trust_projection_failed`, and exits 1
- **AND** it leaves no temporary anchor behind

#### Scenario: A hosted job binds trust before it admits a range

- **WHEN** a hosted job of the product repository bootstraps on either forge
- **THEN** it runs `ethos hook bind-trust --apply` before any `ethos hook commit-range` step
- **AND** no step runs a module that a release does not ship to bind trust

### Requirement: The actor is the executor's own identity

Every catalog command SHALL accept `--actor <identity>`, except a command that hands its words to
a child command, which SHALL pass that flag on unread. A given actor SHALL take precedence over
the inherited `ETHOS_ACTOR` for every reader of the invocation and every child process it starts,
and SHALL NOT outlive the invocation.

#### Scenario: A given actor wins over the environment

- **GIVEN** a Work Lane whose Lease one actor holds, and `ETHOS_ACTOR` naming another
- **WHEN** `status` runs with `--actor` naming the holder
- **THEN** the result reports neither a missing actor nor a different holder
- **AND** a child process of the invocation observes the same actor

#### Scenario: The actor ends with its invocation

- **WHEN** an invocation with `--actor` returns or fails
- **THEN** the inherited `ETHOS_ACTOR`, or its absence, is restored
- **AND** a blank `--actor` leaves the inherited actor in place

#### Scenario: A passed-through command keeps its own flag

- **WHEN** `ethos host run` receives `--actor` among the words of its command, after `--` or
  without it
- **THEN** the child command receives the flag and its value unchanged
- **AND** the run's own actor is the inherited one

### Requirement: A missing or foreign actor continues to its own step

A result that lacks an actor SHALL continue to an `instruction` whose `inputs` name the actor's
flag. A result whose actor is not the holder of a valid Lease SHALL continue to the handoff preview
as a decision. No continuation SHALL name the holder as the actor.

#### Scenario: A missing actor is asked for

- **WHEN** `status`, `plan`, `prove`, `lane prewrite`, `hook admit` or a linked retirement runs
  where the Lease has a holder and the invocation names no actor
- **THEN** the first gap is `invocation_actor_missing` with the lane's branch
- **AND** `next` is an `instruction` with the text
  `rerun the command with --actor <your own identity>`, which names the CLI flag
- **AND** its `inputs` hold one entry, with the name `actor`, the flag `--actor` and a description

#### Scenario: A tool projection reads the same entry

- **WHEN** the operation behind the MCP `status` tool returns a result that lacks an actor
- **THEN** its `next.inputs` hold the same entry of name, flag and description

#### Scenario: A foreign actor is offered the handoff

- **WHEN** the current authority or a linked retirement finds a valid Lease whose holder is not
  the invocation's actor, and the Lease's coordinates are readable
- **THEN** `next` is a `decision` whose argv is the `ethos lane handoff transfer` preview, with
  the Lease's generation, expiry, branch and holder, the actor as the target and the lane as the
  root
- **AND** running that argv reports whether that generation can move

#### Scenario: A Lease without its coordinates names no handoff

- **WHEN** a valid Lease has a holder that is not the invocation's actor, but its generation is
  below 1 or its expiry is blank or absent
- **THEN** the next step is the lane's status, and no argv carries `None` or a blank coordinate

#### Scenario: A missing Lease still continues to its acquisition

- **WHEN** the current authority finds no valid Lease and the invocation names an actor
- **THEN** the next step is the `ethos lane lease reacquire` preview for that actor, as before

### Requirement: A bounded result keeps its native failure excerpt

When a result exceeds its payload budget, ETHOS SHALL keep inline, in each entry that carried
one, a native process failure's identifying fields and the first 20 lines of its output, with a
count of omitted lines. A failure the entry carries under `process_failure` SHALL be kept the
same way, and the entry's own scalar fields SHALL stay beside it. The complete output SHALL
remain in the digest-bound detail artifact.

#### Scenario: A blocked land reports why the native command failed

- **WHEN** a command's result exceeds its budget and an entry it reports carries a native
  process failure
- **THEN** the bounded entry keeps the failure's code, reason, command and first output lines
- **AND** it counts the omitted lines
- **AND** the digest-bound detail keeps the complete output

#### Scenario: A failure entry keeps its own fields

- **WHEN** the entry that carries a failure also names its own state or path
- **THEN** the bounded entry keeps those fields beside the excerpt

#### Scenario: A result within its budget is unchanged

- **WHEN** a result fits its budget
- **THEN** it carries the failure exactly as produced, without an excerpt

### Requirement: An excerpt stays bounded whatever the command wrote

Each kept field and line SHALL be capped in length, so one long line or cause cannot push the
failure's identity out of the result. The failure's output SHALL be stderr when the command
wrote more than whitespace to it, else stdout. When the result still does not fit, entries that
carry no failure SHALL move to the detail artifact before any excerpt does.

#### Scenario: An unbounded stream cannot displace the failure's identity

- **WHEN** the failure's output is longer than 20 lines or its lines are long
- **THEN** each kept field and line is capped
- **AND** the excerpt still fits the budget, counts the omitted lines and names the failure

#### Scenario: The budget gives up ordinary entries before an excerpt

- **WHEN** a bounded result still exceeds its budget after its entries were reduced
- **THEN** entries without a failure move first
- **AND** a failure's excerpt moves only once no ordinary entry remains

### Requirement: A failed check keeps its own message

An executed proof's failed check SHALL keep the gate's own message in its part's diagnostic: the
leading diagnostic's `error` when it carries one, else the first non-empty line of its captured
`stderr`, cut short with a marker past a bounded length. A captured `stdout` that carries a
provider's report SHALL NOT stand in for that message.

#### Scenario: A failed gate keeps its own message

- **WHEN** an executed proof's check fails and its leading diagnostic carries an `error` or a
  non-empty `stderr`
- **THEN** that check's diagnostic in the result carries the message and names the gate
- **AND** a message longer than the bound is cut and marked, while the artifact keeps the whole
  stream
- **AND** a provider gate's JSON `stdout` is not used as the message

### Requirement: A source refusal names both commits and its interpreter

A refusal raised because a check would run an implementation other than the admitted head's SHALL
name the commit the plan requires, the commit that answered, and the interpreter that ran. The
refusal's next action SHALL name the interpreter rather than a command that re-executes in another
runtime.

#### Scenario: A check source refusal names its two commits

- **WHEN** a check bound to the admitted head would run from another implementation
- **THEN** the result names the commit the plan requires, the commit that answered, and the
  interpreter that ran
- **AND** its next action names the interpreter and not a console that re-executes in the selected
  runtime

### Requirement: A proof result carries why an executed gate did not pass

A proof result SHALL carry, for each gate it executed whose verdict is not `pass`, a bounded
excerpt of what its command wrote, under that gate's `data.checks` entry as `failure_output`:
its stderr's lines before its stdout's, each line and the whole excerpt capped, with the streams
it drew on and the count of lines left out. A gate that passed, or did not run, SHALL carry
none. The gap name `gate_failed:<gate>` SHALL keep its present form.

#### Scenario: A gate's cause is only on its stderr

- **WHEN** an executed gate ends `block` and the words that name its cause appear only on its stderr
- **THEN** the result's `data.checks` entry for that gate carries them under `failure_output`
- **AND** the excerpt stays inline even when the result also writes its detail artifact

#### Scenario: A warning on stderr does not hide a cause on stdout

- **WHEN** an executed gate ends `block` with a warning on its stderr and the words that name its
  cause on its stdout
- **THEN** the excerpt carries both, so the cause is visible

#### Scenario: A passing gate carries no output

- **WHEN** an executed gate ends `pass`, or a proof runs no gate
- **THEN** its `data.checks` entry carries no `failure_output`
- **AND** the result is no larger for it than before this requirement

#### Scenario: A result over its budget keeps the same excerpt

- **WHEN** a proof result exceeds its payload budget and reports failing checks
- **THEN** each `bound` failing entry keeps the lines its check recorded, without reading the
  streams again

#### Scenario: A refused proof carries the same excerpt it recorded

- **WHEN** a proof's gates ran and the proof then refuses for a quality obligation or a source
  change
- **THEN** the refusal's `data.checks` carries each failed gate's excerpt
- **AND** the artifact keeps both streams whole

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

### Requirement: Accepted ref restore command

ETHOS SHALL expose `ethos lane restore-accepted` in preview and apply modes to return an accepted
ref that stands at an unattested local head to the latest accepted head that a validated closeout
or a completed signature repair attested. Preview SHALL write nothing and SHALL name one
authorized apply action and the coordinates it would move.

#### Scenario: Preview names the restore

- **WHEN** the accepted ref stands at a head with no validated accepted provenance and a closeout
  or completed signature repair attested an accepted head for that ref
- **THEN** preview reports the unattested head, the latest attested head, its Attestation id and
  the worktrees bound to the accepted branch
- **AND** it names one authorized apply command and moves no ref or worktree

#### Scenario: Nothing to restore or nothing attested is refused

- **WHEN** the accepted head already has validated accepted provenance, or no accepted head has
  been attested for the accepted ref
- **THEN** ETHOS refuses with `accepted_head_already_attested` or
  `accepted_restore_no_attested_head`
- **AND** it leaves the accepted ref and every worktree unchanged

#### Scenario: Stale coordinates or a bound worktree gap refuse

- **WHEN** `--expect-head` names another head than the accepted ref's, or a worktree bound to the
  accepted branch is dirty or holds overwrite-risking content
- **THEN** ETHOS refuses with `accepted_restore_head_mismatch` or the worktree gap prefixed
  `accepted_restore_`
- **AND** it writes nothing

### Requirement: Accepted restore applies through recorded evidence

An authorized apply SHALL require an unchanged accepted head, SHALL record one
`effect:accepted-restore` Attestation before the accepted ref moves, SHALL move the ref through
the Git effect executor, and SHALL sync the worktrees bound to the accepted branch. The report
SHALL name the replaced head and the restored head.

#### Scenario: Apply restores through recorded evidence

- **WHEN** an authorized apply runs with unchanged coordinates
- **THEN** ETHOS records one `effect:accepted-restore` Attestation, moves the accepted ref to the
  attested head and syncs the worktrees bound to the branch
- **AND** the report names the replaced head and the restored head

#### Scenario: Apply resumes worktrees left after the ref moved

- **WHEN** an earlier apply moved the accepted ref to the attested head and recorded its
  `effect:git-ref-update`, and a bound worktree still differs from that head
- **THEN** an authorized apply with `--expect-head` at the attested head records no second restore
  or effect, syncs the remaining worktree, and reports `accepted_restored` with the replaced head

#### Scenario: A bound worktree that cannot sync reports a partial transition

- **WHEN** the ref has moved to the attested head and syncing a bound worktree fails
- **THEN** the report blocks in state `partial_transition` with
  `accepted_restore_worktree_sync_failed:<path>` and names the resume apply command in
  `next_action`

#### Scenario: A second apply finds nothing to restore

- **WHEN** an apply has restored the accepted ref and the command runs again
- **THEN** it refuses with `accepted_head_already_attested` and moves no ref or worktree

### Requirement: A result names the registered repair of each gap

For each distinct code among a result's required gaps whose registry row states a repair, ETHOS
SHALL add one note with that code and that repair to the result's `diagnostics`, and the human
output SHALL print it. A repair equal to the result's next action SHALL NOT be repeated. The notes
SHALL change no verdict, gap, next action or exit status.

#### Scenario: A refused command lists a code with a repair

- **WHEN** a command's result lists `openspec_active_change_ambiguous` with the names of two Changes
- **THEN** its JSON `diagnostics` hold one note of kind `repair` with that code and its registered
  text
- **AND** the human output prints the text on a `repair:` line before the next action

#### Scenario: One code is listed for many subjects

- **WHEN** a result lists the same code for several files
- **THEN** it holds one repair note for that code

#### Scenario: No listed code has a repair

- **WHEN** no required gap of a result has a registered repair
- **THEN** the result is the one that the command returned

### Requirement: A proof refused before its gates names the gates it did not run

When an executing proof with selected gates is refused before its first gate, its `data` SHALL hold
`executed` as false and SHALL list each selected gate under `not_run`. The human output of a result
whose `data` lists gates that did not run SHALL print them on one `not run:` line.

#### Scenario: The repository holds another gap

- **WHEN** `ethos prove --gate native-static --execute` meets a repository whose selected Change is
  incomplete
- **THEN** the result is refused for that gap and `data.not_run` holds `native-static`
- **AND** the human output prints `not run: native-static`

#### Scenario: The plan leaves an axis unproven

- **WHEN** the selected gates leave an axis of the code correctness map unproven
- **THEN** the refusal lists each selected gate under `data.not_run`

#### Scenario: A host proof is refused before its gates

- **WHEN** `ethos prove --host --execute --gate native-static` is refused for an axis that the
  selection leaves unproven
- **THEN** its `data.not_run` holds `native-static`

#### Scenario: The gates ran

- **WHEN** a focused proof runs its selected gates and one of them fails
- **THEN** its `data` lists no gate under `not_run`

### Requirement: A proof refusal carries the repair of its gaps

A proof refused at the plan SHALL take its next action from the remediation table, then from the
registered repair of its first gap, and only then from the generic sentence; a focused proof whose
only refusals are unselected quality axes keeps `ethos prove --execute --json`. A gapped proof
result SHALL carry `data.remediation` with the remediation hints of its required gaps, in the
shape that `land` returns.

#### Scenario: The first gap has a registered repair

- **WHEN** `ethos prove --full` is refused at the plan with `quality_gate_undeclared:behavior`
- **THEN** its `next_action` is the registered repair of that code
- **AND** its `data.remediation` holds the hint for that gap

#### Scenario: The focused-axis next action stays

- **WHEN** a focused proof is refused only for quality axes that its selection did not cover
- **THEN** its `next_action` is `ethos prove --execute --json`

### Requirement: An axis the profile maps to no gate is refused as undeclared

When the repository's code correctness map names no gate for an axis of the code quality floor,
the proof policy SHALL report `quality_gate_undeclared:<axis>` for that axis. A mapped gate that
lacks a verifier for the axis SHALL report `quality_gate_verifier_missing:<axis>:<gate>`, and a
mapped gate whose evidence left subjects unclaimed SHALL keep `quality_obligation_unproven:<axis>`.

#### Scenario: Code subjects without a gate mapping

- **WHEN** a profile declares code subjects and maps no gate for `behavior` and `static-analysis`
- **THEN** the proof policy reports `quality_gate_undeclared:behavior` and
  `quality_gate_undeclared:static-analysis`
- **AND** the registered repair of each names the `[proof]` declaration in `.ethos/profile.toml`

### Requirement: Changed-scope plan explains each selected gate

When `ethos plan --changed --json` compiles required gates, a gate selected through a rule SHALL
name its rule and how it was selected (a direct path match or a consumer relationship); a gate
selected only by the fallback SHALL report the complete-gate fallback reason. The result SHALL
carry one scope state: `empty`, `narrowed`, `complete_unmatched_paths` or `complete_rule_gaps`;
`complete_rule_gaps` wins when gaps and unmatched paths coexist.

#### Scenario: A narrowed plan names each gate's reason

- **WHEN** every changed path matches an active rule and the plan selects a narrowed gate set
- **THEN** the result's scope state is `narrowed`
- **AND** each required gate reports the rule id and either its matched path or the consumer
  relationship that selected it

#### Scenario: Zero changed paths is the empty scope

- **WHEN** fresh Git observation reports zero changed paths
- **THEN** the scope state is `empty` and no gate is selected

#### Scenario: A complete plan says why it could not narrow

- **WHEN** an unmatched changed path or a compilation gap forces the complete gate set
- **THEN** the scope state is `complete_rule_gaps` when any compilation gap exists, and
  `complete_unmatched_paths` otherwise
- **AND** the result lists the unmatched paths or compilation gaps
- **AND** each gate that no rule selected directly reports the complete-gate fallback as its
  reason
