# ETHOS Kernel

## Purpose

ETHOS SHALL persist only Attestation among its semantic roots, compile
transient Commitment from official OpenSpec, and derive transient Facts and
TransitionPlan.

## Requirements

### Requirement: Minimal Semantic Kernel

ETHOS SHALL keep exactly Commitment and Attestation as semantic roots; only
Attestation SHALL persist. Commitment SHALL remain transient acceptance compiled
from one exact official OpenSpec Change, and Facts and `TransitionPlan` SHALL
remain transient and derived. No Claim, Chronicle, Ledger, Campaign,
shared inbox, Lease, ref, task, or stored plan SHALL own normative intent or
reusable authority.

#### Scenario: Repository operation is represented

- **WHEN** ETHOS records a repository operation
- **THEN** the operation is expressible through Commitment, Attestation, Facts,
  and `TransitionPlan` without higher-layer semantic owners
- **AND** Attestations bind evidence without minting authority

#### Scenario: semantic attestation remains optional and bounded

- **WHEN** semantic assurance rather than digest-only proof is required
- **THEN** assurance is a candidate-external, non-authorizing Attestation bound
  to subject, scope, exact HEAD, verifier, verdict, and validity
- **AND** digest-only proof requires no external account or network

#### Scenario: Commitment is compiled, not stored

- **WHEN** ETHOS needs a Change's acceptance meaning
- **THEN** it compiles the Commitment from the exact Git-tree projection of the
  official OpenSpec Change
- **AND** no Commitment record, path, relation graph or workflow state persists

### Requirement: Root Interpretation Boundary

The kernel chain SHALL preserve the root text as a judgment constraint. It
SHALL NOT turn that text into a subsystem, feature map, or low-level implementation label.

#### Scenario: Root text remains canonical and restrained

- **WHEN** ETHOS adds or changes an active code, config, hook, system contract, or
  provider projection surface
- **THEN** that surface cites concrete engineering invariants rather than philosophical labels
  or numbered philosophy references
- **AND** the canonical root text remains in the Product Design Contract rather
  than being duplicated into machine-adjacent derived files
- **AND** derived axiom files remain subordinate to product docs and do not create
  a new truth center

#### Scenario: Lifecycle declarations compile directly into TransitionPlan

- **WHEN** ETHOS evaluates declared gates or a lane lifecycle effect
- **THEN** tracked declarations and current facts compile directly into TransitionPlan
- **AND** no parallel workflow-runtime read model or state store is required
- **AND** generated projections do not outrank source, tests, schemas, docs,
  OpenSpec records, attestations, evidence, or command JSON

### Requirement: Closed Verdict Reduction

ETHOS SHALL derive one public `verdict` from required facts and diagnostics.
The only values are `pass`, `block`, and `unknown`; missing or unverifiable
required facts produce `unknown`, while conflicts, explicit failures, and
warnings produce `block`. Only `pass` may authorize an effect.

#### Scenario: Required facts reduce to a closed verdict

- **WHEN** ETHOS reduces current required facts and diagnostics
- **THEN** missing or unverifiable required facts produce `unknown`, conflicts,
  explicit failures, or warnings produce `block`, and only `pass` authorizes an
  effect
- **AND** the result has no top-level `ok` field

### Requirement: Kernel Result Contract

ETHOS SHALL emit schema-version-`3` JSON result envelopes with `verdict`, `state`, `summary`,
`diagnostics`, `required_gaps`, singular `next_action`, `user_decision_required`, and `data`.
`continuation`, `next` and `missing_facts_or_evidence` are derived fields, not lifecycle state.
`summary.runtime` names the product that produced the result.

#### Scenario: Automation reads command output

- **WHEN** an automation consumer requests JSON output from an ETHOS command
- **THEN** the response is one parseable schema-version-`3` object with the stable result fields
- **AND** it preserves `state` and `required_gaps`, has no plural action field, and derives exactly
  one `continuation` value
- **AND** `missing_facts_or_evidence` equals `required_gaps` only for an `unknown` verdict
- **AND** every reader re-derives `next` from `next_action` and `continuation`; a carried `next` must
  be well formed in this vocabulary and is never trusted, so another runtime's payload of the same
  schema stays readable unless its carried `next` uses a value this vocabulary does not name
- **AND** only a bounded result carries `bound`, which names the full result's detail artifact and
  what the bound left out

#### Scenario: A version-2 payload is refused

- **WHEN** a reader validates a schema-version-`2` payload
- **THEN** it refuses the payload instead of reading it as version 3

### Requirement: Deterministic TransitionPlan

ETHOS SHALL serialize TransitionPlan deterministically, including validation gaps
for invalid dependency sets.

#### Scenario: Proof readiness is planned

- **WHEN** ETHOS plans or runs proof gates
- **THEN** selected gates are represented as ordered TransitionPlan nodes with
  explicit dependencies and validation gaps

### Requirement: Product Core Adopter Isolation

ETHOS SHALL keep adopter-specific domain names out of product Python code.

#### Scenario: Product code is scanned

- **WHEN** architecture tests scan package source files
- **THEN** adopter names are absent from semantic product implementation code

### Requirement: Semantic attestation is receipt-bound and non-authorizing

ETHOS SHALL admit assurance only by validating one Attestation v2 whose
predicate, payload, relations, verifier, validity, exact bindings, and selected
Commitment satisfy the operation query. Membership and digest equality alone
SHALL NOT satisfy the query.

#### Scenario: Attestation is absent or mismatched

- **WHEN** an Attestation is missing, stale, structurally unknown to the
  evaluator, or mismatched
- **THEN** the operation fails closed with a machine-readable gap
- **AND** no Claim mode or receipt-directory fallback is consulted

#### Scenario: Digest-only claim remains portable

- **WHEN** an operation requires only digest-bound proof
- **THEN** it does not require or inspect a semantic receipt directory, account,
  daemon, credential, network operation, or dedicated user
- **AND** no Claim compatibility mode is created

#### Scenario: Semantic attestation has a current semantic scope

- **WHEN** an operation requires semantic assurance
- **THEN** the Attestation binds exact subject, semantic scope, and current HEAD
- **AND** validity and operation-specific predicate evaluation remain required

### Requirement: Semantic identity is schema-versioned and runtime-independent

Each supported carrier SHALL use one immutable schema-version protocol.
Identity-bearing defaults, normalization, canonical projection and digest domain
SHALL agree across source, wheels, package runtimes, hosts and processes. Owners
SHALL validate collection members before normalization; input order SHALL NOT
determine validity or identity.

#### Scenario: The same v2 carrier is interpreted in several runtimes

- **WHEN** exact bytes are loaded from the same Git tree
- **THEN** every runtime produces the same semantic identity
- **AND** a changed interpreter requires a new schema version

#### Scenario: A current v1 carrier is encountered after cutover

- **WHEN** normal plan compilation or mutation loads it
- **THEN** ETHOS blocks before deriving current semantic authority
- **AND** only runtime activation's staged state transition may migrate the
  previous Lease relation

#### Scenario: Equivalent collection permutations are loaded

- **WHEN** two supported carriers contain the same valid semantic collection
  members in different physical orders
- **THEN** both produce the same typed value, canonical JSON, and digest
- **AND** repeated canonical projection is idempotent

#### Scenario: A semantic collection contains duplicate or conflicting members

- **WHEN** normalization observes a duplicate identity or a field-specific
  semantic conflict
- **THEN** ETHOS rejects the carrier before deriving authority
- **AND** sorting never hides or resolves the conflict

### Requirement: Semantic JSON identity respects native byte boundaries

Semantic identity, authority-bearing signature payloads and admission digests
SHALL use one kernel-owned closed canonical JSON byte projection. Raw-content,
Git-object, native-program and presentation bytes SHALL remain under native
owners and SHALL NOT redefine semantic JSON identity. Content-addressed storage
may require exact canonical bytes without restricting ordinary typed input order.

#### Scenario: Semantic JSON identity crosses entry paths

- **WHEN** equivalent valid JSON meaning reaches Commitment, Attestation, Facts,
  TransitionPlan, policy, rule, or independent-verification identity through
  different public entry paths
- **THEN** every path consumes the same canonical UTF-8 bytes
- **AND** Unicode object keys use the one declared ordering
- **AND** values outside the closed semantic grammar fail before hashing or
  signing

#### Scenario: A composed admission projection binds exact observations

- **WHEN** an admission projection contains exact raw-file, Git-entry, or
  implementation digests as members
- **THEN** those nested digests continue to identify their native bytes
- **AND** the enclosing typed admission projection uses the one semantic JSON
  byte protocol

#### Scenario: Exact canonical bytes are required by a storage boundary

- **WHEN** a reader consumes an already content-addressed canonical JSON envelope
- **THEN** it MAY reject byte-level non-canonical representation
- **AND** that check SHALL NOT make ordinary typed input order semantically invalid

#### Scenario: Non-semantic bytes are bound

- **WHEN** ETHOS hashes a raw file, wheel, runtime inventory member, Git object,
  Git transaction program, or rendered output
- **THEN** the native owner hashes the exact relevant bytes
- **AND** the semantic JSON canonicalizer does not normalize or reinterpret them

#### Scenario: A projected checksum has no identity consumer

- **WHEN** a report or normalized projection emits a checksum that no current
  comparison, lookup, signature, CAS, or validation consumes
- **THEN** the checksum and any schema or prose requiring it are removed
- **AND** the underlying typed projection remains available to its real readers

### Requirement: Unknown semantic input is lossless and non-authorizing

The kernel SHALL preserve structurally canonical unknown predicates, payloads,
and relations. Only values understood by the selected operation evaluator MAY
satisfy an authority query.

#### Scenario: A future input kind is received

- **WHEN** its canonical envelope is valid but its semantic kind is unknown
- **THEN** ETHOS round-trips it without reinterpretation
- **AND** it cannot authorize an effect or satisfy required evidence

### Requirement: Durable event-like values are consumed Attestations

ETHOS SHALL retain a durable event-like value only as an Attestation consumed by
a current evaluator or derived projection. Declaration-only streams, generic
event logs, Campaign state, mutable inbox state, and Chronicle authority SHALL
be absent.

#### Scenario: Tracked declarations are loaded

- **WHEN** ETHOS loads its tracked declarations
- **THEN** they contain only currently consumed policies
- **AND** no Campaign or generic event owner is emitted

#### Scenario: local state is initialized

- **WHEN** ignored local state is created
- **THEN** it creates only tables consumed by current behavior
- **AND** generic event and Chronicle CRUD is absent

#### Scenario: ignored local state uses the current contract

- **WHEN** ETHOS initializes disposable coordination state
- **THEN** it creates only the current Lease contract
- **AND** no migration ledger or retired local format persists

#### Scenario: Git-common state stays outside checkouts

- **WHEN** ETHOS resolves mutable state for any linked worktree
- **THEN** staging, cache, and Lease state use the shared Git common directory
- **AND** no checkout gains untracked runtime truth

#### Scenario: A durable governance decision is one Attestation

- **WHEN** a governance decision becomes durable
- **THEN** it is one Attestation v2 in the sole set, not Chronicle
- **AND** no campaign CEL, event table, migration ledger, acknowledgement,
  consumed flag, or inbox cursor is created

### Requirement: Results compose their parts' causes

An aggregate result SHALL reduce its parts' verdicts, block before unknown before pass, and SHALL
keep every part's own gaps: the part's class code first, then at most five of its cause codes, with
one bounded diagnostic that counts the rest. An exception that carries a result SHALL carry all of
its gaps and its verdict class, and a boundary SHALL NOT turn an unknown part into block. A part
that exceeds its deadline SHALL keep what it observed.

#### Scenario: A gate times out during an executed proof

- **WHEN** an executed proof's gate exceeds its deadline
- **THEN** the proof's required gaps list `gate_unknown:<gate>` and then `gate_timeout:<gate>`
- **AND** the proof's verdict is unknown, with one diagnostic that names the gate, its bound and
  its elapsed seconds

#### Scenario: A provider returns after its deadline

- **WHEN** a provider gate's provider returns a report after the gate's deadline
- **THEN** the gate's result keeps that report as returned
- **AND** the gate is unknown with `gate_timeout:<gate>`

#### Scenario: A refusal finds several gaps

- **WHEN** a command refuses because of several gaps
- **THEN** its result lists every one of them, not only the first

#### Scenario: A part reports many causes

- **WHEN** a part reports more than five cause codes
- **THEN** the result keeps its class code and five cause codes
- **AND** the part's diagnostic counts the omitted ones

### Requirement: Gap codes are a registered vocabulary

Every gap code that the product raises SHALL be registered in one packaged table, by a row or as
a member of a declared family prefix. A row SHALL state the code's owning package and MAY state a
one-line meaning, the detail that follows the code's colon, and a fixed repair. A test SHALL
refuse a code raised in the sources and unregistered, and a row that occurs in no source and is
not declared reserved. An unregistered code at run time SHALL be reportable and SHALL NOT raise.

#### Scenario: A new gap code without its row is refused

- **WHEN** a source module raises a code that the registry does not carry
- **THEN** the static registry test fails and names the code and its site

#### Scenario: An unregistered code stays reportable

- **WHEN** a result carries a gap whose code the registry does not carry
- **THEN** the loader reports it as unregistered, and no reader raises for it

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
