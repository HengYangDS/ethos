---
subject: ethos:product-design-contract
role: policy
state: canonical
relations:
  canonical_for: product meaning, semantic kernel, and carrier authority
---

# Product Design Contract

Purpose: own ETHOS product meaning, semantic roots, authority boundaries, and
the invariants every implementation and projection must preserve.

See also: [Kernel Model](../concepts/kernel-model.md), [ETHOS source Terminal Governance Product Design](../plans/terminal-governance-product-design.md "source-only"), and [Command Plane](../reference/command-plane.md).

## Product

ETHOS provides a reliable path for people and interchangeable Agent capabilities from understanding
a problem to evolving a repository and evaluating its use. The product connects value and
observation, research, interpretation and trade-offs, accepted intent, specification and acceptance,
context and capability composition, collaboration and execution, verification and delivery, actual
outcomes, feedback, learning and exit. ETHOS owns, once, what governed repositories share, so each
repository carries only its own purpose.

Rules bind roles. Legislator, author, verifier and approver are roles that a person, an agent or a
team may hold. No rule asks which kind holds a role; a record states each role's holder as recorded,
or that none is. Keeping author and approver apart is a target.

A proof-carrying repository change compiler and transaction protocol forms its small trust kernel.
It compiles accepted intent and fresh observations into a bounded transition, rechecks preconditions
at effect time, and attests what was observed, decided and effected. Three classes sort every
promise made to a governed repository. A **kernel guarantee** is one of these: the loop
`status → plan → prove → land → publish` and its evidence, from accepted intent to attested effect.
An **extension** is a judgement that accepted intent does not decide, or an observation of use
beyond the effect's own result; rules and OpenSpec records carry it, and ETHOS neither enforces nor
attests it. A **product requirement** describes what ships. Accepted text promises as kernel only
what the product enforces. ETHOS composes replaceable Skills, generators, verifiers and observers
with typed I/O, identity/version, permission, cancellation and failure bounds; users need no rival
authority. External generators only propose candidates, without active worktree or Git-common writes
or publication credentials.

Its promise is preserved meaning, actionable uncertainty and recoverable results, not more
governance. Repository formation, gradual adoption, customization, upgrade and the admitted,
attested effects of handoff and exit belong to that responsibility; the choice of when to leave and
what to hand off is an extension's judgement. Deployment and successful checks are intermediate
claims; actual benefit requires observations bound to the deployed identity, environment, baseline
and observation window.

ETHOS is local-first and vendor-neutral. Git, forges, CI, OpenSpec, agent runtimes, and task systems
remain native systems or adapters; none becomes an ETHOS-owned truth store merely by being connected
to it. Local, GitLab, and GitHub observations are distinct proof planes.

## Root Constraint

> 道隐无名，几动于微，法乎自然；
> 生一启元，分二判势，孕三冲和；
> 万象昭幽，度协畛域，枢得环中；
> 物遂其性，化育无穷，是谓玄德。

The verses are authored design analogies, not definitions of Tao or classical proof of any mechanism.
They constrain judgment: preserve meaning with the smallest model, distinguish only what changes
action, keep authority separate from views, and retire a mechanism when its obligation disappears.
[Engineering Axioms](../../system/axioms.md) derive checkable constraints from this section; they do not own product meaning.

## Construction And Evolution Discipline

ETHOS concentrates custom code on compiling repository intent and fresh facts
into admitted, exact, attestable effects. Official carriers, native platform
capabilities and mature tools supply supporting functions. Their admission rests
on demonstrated reductions in total maintenance, operational risk and adopter
burden while preserving required behavior. Custom supporting machinery requires
a demonstrated gap in existing owners or mature alternatives, a bounded semantic
responsibility and an explicit net benefit. A selected replacement removes the
equivalent custom path; wrapping both indefinitely is not convergence.

Declarative inputs use pure extraction, normalization, compilation and evaluation,
then explicit effect adapters. SSOT gives each invariant one owner and change reason;
DRY shares its implementation; MECE separates complete duties; SOLID preserves
substitution and dependency direction. Commands, hooks, CI, SDKs, docs and Skills
project those decisions, retaining distinct authority, lifetime and failure bounds.

Product decisions use Python; another implementation language requires a native
ecosystem boundary or measured benefit that outweighs packaging and maintenance.
Immutable snapshots freeze their transitive values, not only object fields;
structural sharing serves measured update workloads without caching authority.
Tool adoption requires a reproduced gap, its owning repair, consumer acceptance
and retirement of equivalent local machinery, not installation or report counts.

Deep modules provide complete capabilities through small, stable interfaces.
They encapsulate algorithms, policy evaluation and recovery while exposing
required authority inputs, effects, failure evidence and continuations. Thin
adapters translate real protocol and presentation boundaries. An abstraction
earns its place by replacing local machinery and reducing the concepts callers
must understand; the smallest sufficient implementation defines the boundary.

Evolution preserves required product capabilities and unique evidence while
consolidating their implementations. Verified live state migrates into its
current owner, and superseded mechanisms retire in the same bounded sequence.
A required external compatibility contract has an explicit owner and tested
exit condition. These principles apply to ETHOS and every adopter, whose business
meaning stays local; Changes provide independently reviewable, provable increments.

Names identify semantic responsibilities, not development generations. Version
metadata exists only at an independently interpreted compatibility, migration or
evidence boundary, where its owner defines supported meaning and rejects unknown
interpretations. Source commits and digests identify content changes; they do not
justify a second manual revision counter. Package-local implementation details
share their package identity. Historical evidence and native external protocols
retain the identities under which they were created.
Code bindings, including functions, variables, classes and aliases, must not use
`v` plus a number as a development-generation token. Protocol values retain their
native versions; language-aware binding checks do not scan prose or string values.

## Semantic Kernel

| Root          | Owns                                                                                                                                | Cannot own                                                       |
| ------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| `Commitment`  | transient normalized acceptance with exactly `schema_version`, `id`, `acceptance`, compiled from one exact official OpenSpec Change | persistence, paths, relation graph, workflow state or permission |
| `Attestation` | durable verifier-bound observation, judgment, proof or effect with predicate, bindings, validity and evidence                       | implicit authority or a closed predicate ontology                |

`Facts` and `TransitionPlan` are also transient and bound to exact inputs.
Typed meaning, not carrier spelling, governs validity: check members,
duplicates, references and conflicts, then normalize unordered values before
identity. Authority-bearing JSON equality, signatures and admission share one
kernel canonical-byte projection: closed value grammar, UTF-16 code-unit key
order, direct UTF-8 strings and no presentation whitespace. Nested native
Git, file, package or runtime digests keep their own byte identities; an
unused checksum confers no authority and is removed.

Mutation-capable repositories use official OpenSpec Change artifacts as the sole tracked intent,
design, spec, task-progress and archive carrier. ETHOS compiles their exact Git-tree projection;
authors never repeat it in another schema. Commitment contains acceptance meaning only. Paths and
Git coordinates are fresh Facts in a TransitionPlan; a dependency is bound only when its
satisfaction changes admission. Research procedures stay in OpenSpec; durable observations and
conclusions are Attestations.

### Change Relations And Learning

Change dependency inquiry and experimental learning are product capabilities; they do not require
permanent relationship or experiment entities. An edge in a Change DAG exists only when the current
official Change names a prior result as an admission prerequisite and the current `TransitionPlan`
binds its exact Git object or Attestation, and admission fails closed if it is absent. Git ancestry
and the official OpenSpec archive provide history. A resolver may project predecessors, successors,
ready work, and blocked work from those facts, and the public reader exposes that query when it
changes the next legal action, but it never stores the projection as another graph.

A hypothesis, falsifier, or experiment procedure belongs in official OpenSpec
design and tasks. Its execution occurs in an owned Work Lane selected for the
exploration when isolation is useful. Observations and conclusions become
Attestations only when they must survive the execution. A later Change adopts a
result by naming it as current intent and binding its evidence; neither
`Commitment` nor `Lease` gains hypothesis, experiment, predecessor, or successor
fields. A negative or inconclusive result may still be retained as a
verifier-bound Attestation; it does not become a new workflow state.

### OpenSpec Acceptance And Closeout

A valid official Change always compiles a deterministic acceptance value. A
Change with requirement deltas compiles those requirements and scenarios; a
valid `skip_specs: true` Change compiles its acceptance from official metadata,
proposal, design, and tasks without inventing a no-op requirement. Authoring
readers distinguish an uncommitted or unavailable working-tree projection from
an unadopted repository. Executed proof binds an exact committed Git tree unless
an operation explicitly defines a different immutable input.

Source acceptance, delivery and whole-Change completion are distinct claims.
The same official Change may accompany candidate, accepted and release source
while its delivery or actual-use obligations remain open. Source acceptance
requires exact applicable proof and current effect authority; task completion
records observed results. Archive follows completion of the declared obligations,
not merely integration readiness. A source-only Change may complete and archive
before integration without imposing that order on delivery-inclusive Changes.

Archive moves official artifacts; it does not erase proof identity. Before or as
part of archive, ETHOS binds the compiled Commitment, source commit and tree,
selected artifact identity, and archive effect. Subsequent closeout selects the
applicable proof Attestation by predicate and exact bindings, not by scanning the
current archive as a database and not by substituting a transport, worktree, or
Git-effect receipt. Reopening or superseding intent creates a fresh official
Change; it does not mutate historical acceptance.

Repository-transition proof binds the official acceptance at its exact source
commit whether that intent is active or preserved by an attested archive effect.
The authoring Lease's later expiry or retirement does not erase source evidence;
each integration, publication or subsequent write still needs fresh authority.
Changing task progress changes source identity and requires new exact evidence,
even when the accepted meaning is unchanged.

ETHOS compiles `(Commitment, Facts, prior Attestations)` into a TransitionPlan,
then freshly admits exact CAS effects, post-observes and attests them. CLI, SDK,
CI, forge, docs and agent views project results without acquiring authority.

`Continuation` is a pure, non-persistent projection from the schema-version-`3`
result and current authoritative facts. The result preserves `state` and
`required_gaps`, exposes singular `next_action` and `user_decision_required`,
and derives `continuation` as exactly one of `continue`, `await-user`,
`blocked`, or `done`. `missing_facts_or_evidence` derives from `required_gaps`
only for an `unknown` verdict. Continuation never becomes a second lifecycle
state.

### Model Promotion

A `contradiction` or `model_gap` means that valid input cannot be reconciled or
represented losslessly. It blocks effects and retirement that depend on the
unresolved meaning or authority, not independently admissible work. Preserve the
conflicting scenarios and evidence, promote the smallest affected model
boundary, recompile dependent plans and projections, verify coverage, then
absorb or retire the residue. Do not add an exception, alias, fallback, shim,
or parallel truth. `model_promotion_required` is the explicit blocking outcome
while that work remains open.

### Recursive Domain Feedback

Feedback is a product capability for every adopted repository in its own business
semantics; ETHOS self-hosting is one instance. The repository owns its goals,
domain models, constraints, success criteria and authorized judgments. ETHOS
connects their sources, accepted intent, effects, evidence and revision without
substituting its own development metrics for business success.

Feedback can correct actual use, methods, governing models, or the understanding
of purpose and assumptions. Evidence can challenge an upper layer, whose revised
meaning must then be recompiled through dependent layers. These are analytical
lenses, not four new entities or workflows. Model Promotion may replace existing
abstractions destructively while preserving required meaning and retiring their
superseded consumers. Revised goals or standards require authorized intent
alignment, not silent relaxation to make a result pass.

The feedback mechanism itself remains subject to correction. Closure requires
applicable evidence for its declared claim: technical verification, delivery and
business outcomes remain distinct. Cross-repository learning may propose shared
mechanism improvements, but does not transfer another repository's authority or
private business context.

## Invalid-State Taxonomy

The invalid-state taxonomy is open, not a closed ontology. Operations may
preserve an unknown signal, but only predicates understood by the selected
operation may authorize an effect. At minimum, these blocking classes remain
machine-distinguishable:

```text
unknown_required_fact
ambiguous_authority
stale_binding
contradiction
model_gap
model_promotion_required
```

A new class is admitted by Model Promotion when it preserves a distinction that
changes evaluation or recovery; it is not introduced merely to label history.

## Git-Native Repository Substrate

ETHOS uses Git trees, refs, exact heads and compare-and-swap updates, not a generic VCS abstraction.
The release binding, `.ethos/release.toml`, maps physical names to release, accepted, candidate,
authoring and proposal roles; dirty, foreign, unknown, unbound and stale resources remain
observe-only until freshly admitted. A Lease stores only lane, holder, generation and expiry. Git,
index, worktree, OpenSpec, proof and effect facts are re-observed rather than copied into it.

Destructive retirement first coordinates every actual writer through disposal, then reviews selected
content and rechecks the exact preimage. A handoff, lock or empty process scan alone does not prove
quiescence; drift or unknown liveness blocks. The protocol does not isolate uncooperative same-UID
writers.

### Lane, Review, And Integration Roles

Authoring refs, named `work/*` by default, author; candidate integrates locally; proposal refs,
named `proposal/*` by default, project a trusted object for review without becoming another lane.
ETHOS protects only the accepted and release refs, named `dev` and `main` by default; adopters may
rename refs but preserve the roles. Review admits exact objects and introduced commit ranges without
requiring a candidate checkout, completed proof or early archive. Accepted and release destinations
keep their separate obligations. Trusted prior policy judges an unaccepted target; detached CI
observes without local Lease or authority.

Developers use MR/PR review when they cannot update protected refs; maintainers may accept the
reviewed object by exact CAS. A proposal retires after its object is accepted into the accepted ref
and review closes, independently of a later release. An unabsorbed closed proposal retires while an
owned Work Lane or its review's peer ref retains its object. Lease loss preserves Git content. One
public reconciler uses fresh facts to continue, transfer, reacquire, preserve, absorb or retire
owned, foreign, expired, missing and unbound lanes. Clean equal or ancestor lanes retire by
deletion-only CAS only after checking ref, worktree, owner and unique content; dirty or ambiguous
work remains preserved.

A separate clean topic may retire when another distinct local topic ref retains all its commits. An
immutable receipt binds source, retained ref/OID, accepted OID, actor and target coordination;
absent Lease need not be resurrected. Recovery rechecks objects within CAS. Candidate or protected
refs cannot serve as retained topics or deletion targets. Reachability preserves history, not
semantic acceptance; surviving unique meaning remains an obligation. This zero-product effect
carries no Commitment or authoring authority.

A zero-product Git DAG reconciliation may add a signed descendant only when its tree and compiled
Commitment are unchanged and its additional parent is an observed accepted peer. Exact parents,
tree, signature, actor and CAS are bound; no merge compatibility carrier is introduced.

Cooperating lanes may integrate several contributions or a proved synthesis;
competition may select one or none, and exploration may retain only negative
or inconclusive evidence. All-drop never authorizes destruction of useful
results: accept them into their owner or preserve exact recoverable evidence
before retirement. Agents coordinate overlapping owners; exploration's gain,
conflict, risk and proof cost govern capacity, not a fixed queue or winner rule.

### Local Object Authority And Remote Projection

Local Git owns publication objects for zero, one or many declared peers. Each
receives the same selected commit and annotated-tag OIDs; peers never source
one another, and no provider may rebuild, amend or re-sign. One deterministic
bounded plan records each effect. Before a peer mutates, recheck source trust,
proof, target policy and old refs; prior success or equality is not fresh
authority. Keep confirmed partial effects, UNKNOWN observations and fresh
recovery distinct. A peer temporarily behind within the declared window is
pending, not divergent; beyond it unequal OIDs are divergence. Local-only
success claims no remote or hosted result.

### Binding Taxonomy

Hard bindings name subject, predicate, scope, validity and expected Git state;
mandatory bindings name profile-selected obligations; optional bindings name
native capabilities or explicit absence. None transfers authority between
proof planes. Admission binds exact Commitment and fresh Facts before conflicts;
historical Attestations remain queryable until their lifetime ends, without
invalidating another input.
Proof selects predicate, Commitment, commit, tree, policy, verifier and plane;
newer transport, worktree or ref receipts cannot substitute.

### Configuration Boundaries

Repository source owns behavior, `system/` machine contracts, tool-named `.config/checks/<owner>/`
native inputs and provider files provider syntax. The packaged `system/gates.toml` holds the
obligations ETHOS owns for every repository; each repository, ETHOS included, declares its own gates
in its profile or in the registry file its profile names. Native configs and locks own tool policy
and versions. Projections link rather than copy.

## Isomorphic Adopter Governance

ETHOS and an adopted repository use the same kernel and transaction protocol. Facts select ETHOS's
obligations; profiles declare a repository's gates, values and proof depth, and adapters select
native carriers; none creates another command plane, ontology, or truth store. This is not product
cloning: each repository keeps its domain model, product layout and provider shape; the
[ETHOS source repository paradigm](../decisions/dr-0012-repository-paradigm.md "source-only") fixes
only shared carriers. A repository's obligations are a function of the carriers it authors and the
values it declares, the same under any name, profile id, registry path, location or history. The
ETHOS product that judges a repository supplies the shared ones, from the repository's own tree when
that tree builds the product.

The semantic kernel remains independent of OpenSpec types. A mutation-capable repository still pins
verified OpenSpec as its sole Change carrier (above). A repository may omit OpenSpec only while it
remains observation-only; material governed mutation then fails closed.

Before ETHOS introduces any carrier, schema, persisted record, command-local receipt, lifecycle
state, or semantic type, the design must answer all three questions affirmatively:

1. Is the obligation absent from official OpenSpec, Git, Commitment,
   TransitionPlan, Attestation, and the existing effect adapters?
2. Would deleting the proposed entity make a required invariant mechanically
   unprovable rather than merely less convenient?
3. Does the entity have one bounded owner and an explicit terminal deletion or
   retention condition?

Failure of any question means the entity is not admitted.

### First-Hour UX

The first hour starts with one bounded reader. `status` exposes facts,
authority, gaps, coordination signals, and one continuation without minting
truth. The user or agent executes only the selected action, then re-observes.
`adopt` binds an external repository through an explicit, reviewable plan,
initializes and verifies OpenSpec for mutation-capable use, and does not create
a parallel lifecycle. Hidden lane and hook operations support admission only.

The public product surface is deliberately small and capability-complete:

| Surface                     | Role                                                                                                                                              |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| CLI                         | Human-readable progressive disclosure and stable machine JSON over the same result.                                                               |
| Python SDK                  | Typed in-process access to kernel compilation, observation, evaluation, and projection without shell parsing.                                     |
| Schemas and conformance kit | Language-neutral contracts, fixtures, and expected verdicts for independent clients.                                                              |
| MCP                         | Delivered, discoverable protocol access to the same application operations; activation is optional and protocol sessions own no repository truth. |
| Skills                      | Version-matched, portable guidance and capability discovery, derived from current repository context rather than a second lifecycle.              |
| A2A adapter                 | Optional interoperability over explicit capability contracts, without another task or authority store.                                            |
| CI and forge projections    | Native provider syntax that invokes the same declared proof capabilities and preserves proof-plane identity.                                      |

UX and DX are kernel properties, not documentation polish. A normal path asks only for facts that
change the next action; advanced detail is available without hiding a gap. Every block names what
happened, why it blocks, its evidence or missing fact, the one safe next action, and whether a human
decision is required. Human and JSON views preserve the same verdict and semantic identifiers. Local
operation is deterministic and offline after bootstrap. An explicitly selected installed product
supplies ETHOS; the target repository supplies its intent, policy, source and project toolchain.
Product identity, repository selection and project environments are distinct. No adopter needs an
ETHOS checkout or developer environment. Native macOS and Linux are the supported platforms.
Homebrew is a supported installation channel; packaging internals do not dictate repository
semantics. CLI, SDK, MCP and Skills expose the same current context, available capabilities, gaps
and safe continuation. Adoption is previewable, idempotent, minimally invasive, reversible before
first governed effect, and cleanly uninstallable without leaving hooks, generated truth, or a second
control plane.

Continuation coordinates are typed by route: an execution session, execution
cell, and thread operation are not interchangeable. A long mutation writes its
deterministic receipt before the effect and reports whether the child process is
still live, whether mutation occurred, and the sole safe continuation. An
unsupported capability, wrong continuation route, and provider finalization
failure remain distinct; an observation failure never invites replay of a
possibly completed mutation. CLI examples use named arguments wherever a
positional value could be parsed as an option.

ETHOS starts a repository-declared command without confining it: the launch path
resolves its first word, and its child inherits the launch environment. Failure
evidence preserves the resolved binary, argv, cwd, redacted effective path,
actor, exit status, stdout, stderr, and receipt path. Automated operation never
opens an interactive password or credential prompt; unavailable non-interactive
authority blocks before effect and returns one actionable command.

### Runtime And State Authority

Product and distribution versions, source commit/tree, package and runtime
digests, repository role and installed selection are distinct identities. A
released version never names different bytes. Public version and status expose
the selected identities, including the embedded OpenSpec version.

Runtime activation preflights the complete offline closure and state schema,
stages a public migration or safe reset, verifies a new immutable generation,
then switches the selector and rebinds hooks. Failure restores selector, hooks
and state to their exact pre-state; later reclamation failure does not undo a
successful activation. Product supply and repository toolchains remain distinct.

One runtime owner reclaims only exact owned generations after fresh selected
runtime, configuration, native process and interpreter-binding observations.
Each deletion rechecks dependencies and directory identity under the selector
fence. Unknown observations defer deletion; results distinguish removed,
retained and deferred resources. Historical provenance alone does not retain an
executable, and recovery uses the current selected runtime rather than replaying
a historical path. Retry starts from fresh facts; permission repair stays
inside owned generations. The selector lock coordinates runtime actors, not
uncooperative same-user processes or external configuration writes.

Each dependency and embedded tool has one native declaration owner; locks and
consumers project it. Release freshness checks the publisher's stable channel,
version and embedded bytes across production, build, development,
package-manager, interpreter, CI Action and container supply. A `latest` label,
non-prerelease spelling or current wrapper cannot alone establish stability.
Observations bind source, time, selected version and immutable artifact;
regenerated locks and hashes must agree with the resolved closure, executed
environment, built package, installed runtime and provider projection. Proof
never resolves floating versions or treats compatibility testing as current
default selection.

Incompatible dependencies, absent stable releases and unobservable publishers
remain explicit gaps. Repair or replace the owner rather than forcing a
transitive override or retaining an older preview by default. A requested
exception needs explicit user approval and an exit condition; it never
satisfies the latest-stable claim. Acceptance requires compatible quality
evidence and immutable installed readback, not lock agreement alone.

### Bounded Maintainer Recovery

Normal governance must remain escapable when the governor itself is inconsistent.
A maintainer break-glass transition is admitted only with an exact object, path,
or ref scope; current preconditions; explicit reason; non-interactive authority;
deterministic receipt; and mandatory post-effect observation and re-entry. It
cannot become a permanent hook bypass, wildcard permission, or substitute for
repairing the product owner.

Materiality is positive and semantic. Architecture, policy, behavior, and
durable user contracts require an official Change. A factual correction to a
projection may use a lean maintainer path only when fresh comparison proves that
it changes no product semantics, acceptance, or executable policy; that path is
still exact, reviewed, auditable, and Attested.

### Documentation, Evidence, And Operational Resources

Documentation follows reader purpose and semantic ownership; the [Docs Registry](docs-registry.md)
owns its entrypoints, directory routes and Decision Records. Evidence survives only with a producer,
consumer, exact binding and retention lifecycle. Attestations retain results while a reader can
still select them, custody retains the files they bind until release, Git retains history, and
current owners retain still-valid obligations.

[Module Layout Rules](../../rules/module-layout.md) own physical source shape. Each quality property
has one executable owner, using native tools where they suffice. Documentation explains contracts
and reasons rather than copying policy. Configuration lives in the configuration plane, grouped by
consuming tool, and the root carries only the repository paradigm's protocol entries. Commands,
editors, hooks and CI evaluate the same policy and base.

Quality requirements precede observed results. Combined Python line-and-branch coverage is at least
95 percent over the declared product surface, enforced by default and full proof and local CI on
current-HEAD evidence. Debt fails; tests must distinguish independently chosen outcomes rather than
mirror settings. Formatting, lint, schema, links, security, portability and source budgets apply to
each meaningful admitted carrier. Narrow-owner budgets cannot be offset by other source classes;
generated outputs and archived OpenSpec records are reported separately from maintained generators,
active intent, config and docs. Size constrains maintenance cost, not correctness; relabeling,
cosmetic compression, removed necessary tests or automatic limit increases are invalid repairs.
Supported modern Python and native macOS/Linux behavior retain their declared floor.

Every temporary, runtime, supply, test and generated tree has one owner and a bounded liveness fact.
Normal completion finalizes it; crash recovery scavenges only exact owned roots while protecting
live users. Tests share read-only, content-addressed supply instead of full per-case copies. Cleanup
budgets count items, inodes, latency and indexing pressure as well as bytes; broad deletion, global
monkeypatches, generic retries and longer TTLs are not correctness.

### Evidence Planes And Completion Claims

Author identity, Git object signature, transport authentication, forge-side
verification, hosted CI, release assets, local proof, and installed runtime
readback are independent evidence planes. Generated commits must use a subject
admitted by repository policy. A claim names exactly which planes were freshly
verified; success in one never implies another.

Independent verification is selected by the asserted risk, proof policy, or
requested completion plane. It is not a universal second implementation or a
default heavyweight blocker for every Change. When required, it uses an
independent verifier and preserves that plane explicitly; when not required,
its absence cannot invalidate a complete claim on another declared plane.

Public prose, examples, diagrams, architecture projections, and brand assets are views of the same
source meaning. They are accessible and navigable, and they answer to one standard of writing,
fidelity, clarity and elegance (`信、达、雅`), which the [Writing Standard](writing-standard.md)
defines. Visual appeal never permits a second ontology or an unverified completion claim.

## Feedback Intent Preservation

Intent formation separates open, challengeable interpretation of sources,
assumptions and trade-offs from deterministic compilation of accepted meaning
and fresh facts into acceptance, proof duties and plans. The compiler cannot
certify natural-language understanding. Source availability, scoped constraint
accounting, accepted interpretation, sufficient checks, observed effects and
achieved goals are separate claims.

Every relevant constraint in a declared source scope is retained, excluded by
an authorized decision or left unresolved. Positive and negative examples
challenge the interpretation, including non-goals, exceptions, environment
assumptions and system guarantees. Requiring a winner contradicts an all-drop
source even if self-authored tests pass. Official OpenSpec owns accepted intent;
source maps are rebuildable views. Reading every selected file does not prove
that all human constraints were found or understood.

Conversation and feedback are inputs, not authority by repetition. Later direct
human guidance supersedes earlier guidance only on the same subject. Delegated
observations, inferences and remedies are judged separately. Source, tests,
Git, runtime and hosted results establish implementation facts, never reverse-
define intent. Transcripts, host memory, summaries, classifications and scratch
files are non-authorizing context. Recover each distinct obligation, not every
message, and give it exactly one disposition:

- `accepted`: map to a current owner, acceptance boundary and proof path;
- `superseded`: identify the later governing instruction on the same subject;
- `pending verification`: name the missing fact, contradiction or model gap;
- `rejected`: record the reason in the governing official Change.

Place accepted meaning by lifetime: this contract owns product meaning; the
[ETHOS source terminal plan](../plans/terminal-governance-product-design.md "source-only") owns
unfinished order and exits; official OpenSpec owns bounded Change intent and progress; a necessary
Decision Record keeps cross-Change rationale; source, schemas, config, rules and tests own
executable behavior; raw material remains temporary until coverage is proven, then retires. A
carrier changes only when its invariant, owner, acceptance and verifier remain traceable. Recurring
lessons repair the existing product, rule or useful Skill, not a feedback ledger, shadow registry,
memory authority or restatement Skill. This is an agent method's rule; ETHOS enforces no refusal for
it.

## Bounded Change Granularity

One official OpenSpec Change owns one bounded intent and its task progress. It is
too large when its open obligations cannot be ordered, reviewed, proved, and
closed as one coherent outcome. Split only when each resulting Change can land a
useful semantic outcome without duplicating authority or progress. Moving an
obligation never counts as implementing it.

New intent does not expand an active Change merely because it arrives before closeout. Create
another official Change after the current atomic boundary, or record a non-authorizing Attestation
when only evidence must survive. When a specific prior result is a genuine admission prerequisite,
the current TransitionPlan selects its exact Attestation and fails closed if it is absent.

Concurrency is decided from fresh lane ownership, exact candidate effects, and
current conflicts rather than predicted path globs. Capacity, risk, overlap, and
proof cost may inform the decision, but no queue, mutable program state,
parallel task list, dependency ledger, or lifecycle database selects current
work. Integration remains a short exact-CAS boundary.

## Projection Homomorphism

A projection is homomorphic only when it preserves the source assertion's
identity, subject, predicate, scope, plane, bindings, validity, provenance, and
absence reason. It may reduce presentation, but must not invent authority,
conceal a required gap, or reverse-own its source. External observations enter
the kernel as Facts or Attestations with their verifier and validity boundary;
their rendered dashboards, indexes, and command output remain projections.

## Invariants

1. One durable obligation has one narrow semantic owner across ETHOS and every governed repository.
2. Every effect is compiled, evaluated, freshly admitted and applied by exact CAS.
3. Unknown required facts, ambiguous authority, stale bindings and conflicts block.
4. Historical source bytes remain recoverable through Git without becoming current authority.
5. Profiles retain native domains and layouts; complete mutation uses verified OpenSpec.
6. OpenSpec owns tracked intent; Commitment is transient and Attestation durable.
7. Change relations and experiments derive from existing carriers, not new stores.
8. Lease owns lane-holder coordination; Git and proof facts are observed afresh.
9. Local Git owns objects; each declared remote receives the same OIDs or reports its state.
10. Work, candidate, proposal, accepted and release stay distinct; proposal retires after accepted,
    not release.
11. Runtime activation, state migration, hooks and rollback form one immutable transaction.
12. Docs, evidence, config, temporary roots and modules need owners, consumers and lifecycles.
13. Each recovered obligation is accepted, superseded, pending verification or rejected.
14. Official and mature capabilities precede custom machinery; pure decisions precede effects.
15. Superseded compatibility, feedback ledgers and memory-backed product truth retire.
