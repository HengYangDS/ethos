---
subject: ethos:product-design-contract
role: policy
state: canonical
relations: {}
---

# Product Design Contract

Purpose: own ETHOS product meaning, semantic roots, authority boundaries, and the invariants every
implementation and projection must preserve.

Two pages carry the parts of this contract that a reader needs for one task, and each section on
them keeps the scope it had here. The [Adoption Contract](adoption-contract.md) owns bindings and
proof selection, configuration boundaries, the public product surface and the first hour of adopting
a repository. The [Recovery Contract](recovery-contract.md) owns runtime, state and dependency
supply authority, bounded maintainer recovery and which changes are material enough to need an
official Change.

See also: [Kernel Model](../architecture/kernel-model.md),
[ETHOS source Terminal Governance Product Design](../plans/terminal-governance-product-design.md "source-only"),
and [Command Plane](../reference/command-plane.md).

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

The verses are authored design analogies, not definitions of Tao or classical proof of any
mechanism. They constrain judgment: preserve meaning with the smallest model, distinguish only what
changes action, keep authority separate from views, and retire a mechanism when its obligation
disappears. [Engineering Axioms](../../system/axioms.md) derive checkable constraints from this
section; they do not own product meaning.

## Construction And Evolution Discipline

ETHOS concentrates custom code on compiling repository intent and fresh facts into admitted, exact,
attestable effects. Official carriers, native platform capabilities and mature tools supply
supporting functions. Their admission rests on demonstrated reductions in total maintenance,
operational risk and adopter burden while preserving required behavior. Custom supporting machinery
requires a demonstrated gap in existing owners or mature alternatives, a bounded semantic
responsibility and an explicit net benefit. A selected replacement removes the equivalent custom
path; wrapping both indefinitely is not convergence.

Declarative inputs use pure extraction, normalization, compilation and evaluation, then explicit
effect adapters. SSOT gives each invariant one owner and change reason; DRY shares its
implementation; MECE separates complete duties; SOLID preserves substitution and dependency
direction. Commands, hooks, CI, SDKs, docs and Skills project those decisions, retaining distinct
authority, lifetime and failure bounds.

Product decisions use Python; another implementation language requires a native ecosystem boundary
or measured benefit that outweighs packaging and maintenance. Immutable snapshots freeze their
transitive values, not only object fields; structural sharing serves measured update workloads
without caching authority. Tool adoption requires a reproduced gap, its owning repair, consumer
acceptance and retirement of equivalent local machinery, not installation or report counts.

ETHOS judges only the inputs it can judge completely and never re-enacts another tool's judgment:
what bash, Git, uv or Prettier accepts is learned by running or reading that tool, not from a copy
of its rules. An input that ETHOS cannot judge becomes a reported gap or a decision left to a
person; a false gap is acceptable, a false pass is not. Before ETHOS writes a file that another tool
reads, it reads that tool's rules for the file, and a repository setting that ETHOS fills is tested
against each refusal of the tool that reads it.

Deep modules provide complete capabilities through small, stable interfaces. They encapsulate
algorithms, policy evaluation and recovery while exposing required authority inputs, effects,
failure evidence and continuations. Thin adapters translate real protocol and presentation
boundaries. An abstraction earns its place by replacing local machinery and reducing the concepts
callers must understand; the smallest sufficient implementation defines the boundary.

Evolution preserves required product capabilities and unique evidence while consolidating their
implementations. Verified live state migrates into its current owner, and superseded mechanisms
retire in the same bounded sequence. A required external compatibility contract has an explicit
owner and tested exit condition. These principles apply to ETHOS and every adopter, whose business
meaning stays local; Changes provide independently reviewable, provable increments.

Contracts are stated positively. Code, tests, specifications, documents, configuration, deletions
and migrations assert the complete accepted set by equality: a closed set, an exact allowlist, a
positive equality or a declarative list. A retirement names the set that remains, and the retired
name stays only in the history; a test that asserts one retired name, file, setting or behavior
absent is a reverse patch, which the repository paradigm reports as `positive-contract`. A refusal
or security boundary is a positive contract of its own: the product declares the inputs it refuses,
with the reason they are refused, and its test asserts over that declared set.

Names identify semantic responsibilities, not development generations. Version metadata exists only
at an independently interpreted compatibility, migration or evidence boundary, where its owner
defines supported meaning and rejects unknown interpretations. Source commits and digests identify
content changes; they do not justify a second manual revision counter. Package-local implementation
details share their package identity. Historical evidence and native external protocols retain the
identities under which they were created. Code bindings, including functions, variables, classes and
aliases, must not use `v` plus a number as a development-generation token. Protocol values retain
their native versions; language-aware binding checks do not scan prose or string values.

## Screen Surface

A command's result is one value with two renderings: a human frame for a person at a terminal and
a machine document for a program reading standard output. The program's presentation module derives
both from that value. A repository names the exact modules that write its screen streams as
`modules` under `[screen]` in `.ethos/profile.toml`; the repository paradigm reports a write to
standard output outside them as `screen-output` and a write to standard error outside them as
`structured-logging`.

The human frame names the command and its state first, then each reason, then the next command or
the fix; a result that waits for a person says so. Labelled fields align in one label column and
wrap to the display width: the terminal width, then `COLUMNS`, then 80 columns, counting East Asian
wide characters as two cells. Output that is not a terminal carries no ANSI escape and no line is
cut to the width. Colour is written only when the stream is a terminal, `NO_COLOR` is unset and
`TERM` is not `dumb`. A refusal states one problem as title, evidence, impact and fix.

The machine document is one JSON object on standard output for each invocation, a refusal
included: two spaces of indent, keys in declared order, one trailing newline. It opens with its
version, `schema_version` as an integer, then its outcome, `ok` as a boolean or the closed verdict
the program already declares, before any other key. A refusal carries a `problem` object of title,
evidence, impact and fix. With `--json`, standard output holds that document and nothing else;
diagnostics stay on standard error.

Diagnostics that are not a result are logs: they go to standard error through the language's
structured logger — Python `logging`, Go `log/slog`, Rust `tracing`; a language without one uses
the logger its presentation module names — configured once in the presentation module. The logger
writes a human-readable record when standard error is a terminal and one JSON object per line
otherwise; `LOG_FORMAT`, `human` or `json`, overrides that choice. Levels are error, warn, info and
debug, with info the default and debug enabled by the caller. Records carry structured attributes,
never a secret value, and a result is never logged.

The exit status tells success from failure in both renderings, so a caller decides by the status or
the document and never by parsing human text.

## CLI Surface

A command-line program presents itself through help, usage errors and its version, and a caller
tells its outcomes apart by exit status. This section states those observable rules; the
`Screen Surface` rules for the machine document, colour and diagnostics hold for them unchanged.

Given `--help` or `-h`, a command prints its help to standard output and exits 0. The help lists
every option and argument the declaration that parses the command accepts, and is generated from
that declaration, not kept as a second text.

A usage error — an unknown option or command, or a missing or invalid argument — writes the
reason to standard error, with the usage or a next step that shows it, and exits 2. Without
`--json`, standard output stays empty; with `--json`, it holds the refusal document of
`Screen Surface` and nothing else. Any other failure exits non-zero; 0 means success.

Each command-line program the repository installs (a console script, a built binary or a package
`bin`) answers `--version` by printing one line to standard output that begins with the command's
name and the version of the package that installs it, `<name> <version>`, and exits 0. The
version comes from the single source that versions that package, not from a value kept beside it.

## Semantic Kernel

| Root          | Owns                                                                                                                                | Cannot own                                                       |
| ------------- | ----------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------- |
| `Commitment`  | transient normalized acceptance with exactly `schema_version`, `id`, `acceptance`, compiled from one exact official OpenSpec Change | persistence, paths, relation graph, workflow state or permission |
| `Attestation` | durable verifier-bound observation, judgment, proof or effect with predicate, bindings, validity and evidence                       | implicit authority or a closed predicate ontology                |

`Facts` and `TransitionPlan` are also transient and bound to exact inputs. Typed meaning, not
carrier spelling, governs validity: check members, duplicates, references and conflicts, then
normalize unordered values before identity. Authority-bearing JSON equality, signatures and
admission share one kernel canonical-byte projection: closed value grammar, UTF-16 code-unit key
order, direct UTF-8 strings and no presentation whitespace. Nested native Git, file, package or
runtime digests keep their own byte identities; an unused checksum confers no authority and is
removed.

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

A hypothesis, falsifier, or experiment procedure belongs in official OpenSpec design and tasks. Its
execution occurs in an owned Work Lane selected for the exploration when isolation is useful.
Observations and conclusions become Attestations only when they must survive the execution. A later
Change adopts a result by naming it as current intent and binding its evidence; neither `Commitment`
nor `Lease` gains hypothesis, experiment, predecessor, or successor fields. A negative or
inconclusive result may still be retained as a verifier-bound Attestation; it does not become a new
workflow state.

### OpenSpec Acceptance And Closeout

A valid official Change always compiles a deterministic acceptance value. A Change with requirement
deltas compiles those requirements and scenarios; a valid `skip_specs: true` Change compiles its
acceptance from official metadata, proposal, design, and tasks without inventing a no-op
requirement. Authoring readers distinguish an uncommitted or unavailable working-tree projection
from an unadopted repository. Executed proof binds an exact committed Git tree unless an operation
explicitly defines a different immutable input.

Source acceptance, delivery and whole-Change completion are distinct claims. The same official
Change may accompany candidate, accepted and release source while its delivery or actual-use
obligations remain open. Source acceptance requires exact applicable proof and current effect
authority; task completion records observed results. Archive follows completion of the declared
obligations, not merely integration readiness. A source-only Change may complete and archive before
integration without imposing that order on delivery-inclusive Changes.

Archive moves official artifacts; it does not erase proof identity. Before or as part of archive,
ETHOS binds the compiled Commitment, source commit and tree, selected artifact identity, and archive
effect. Subsequent closeout selects the applicable proof Attestation by predicate and exact
bindings, not by scanning the current archive as a database and not by substituting a transport,
worktree, or Git-effect receipt. Reopening or superseding intent creates a fresh official Change; it
does not mutate historical acceptance.

Repository-transition proof binds the official acceptance at its exact source commit whether that
intent is active or preserved by an attested archive effect. The authoring Lease's later expiry or
retirement does not erase source evidence; each integration, publication or subsequent write still
needs fresh authority. Changing task progress changes source identity and requires new exact
evidence, even when the accepted meaning is unchanged.

ETHOS compiles `(Commitment, Facts, prior Attestations)` into a TransitionPlan, then freshly admits
exact CAS effects, post-observes and attests them. CLI, SDK, CI, forge, docs and agent views project
results without acquiring authority.

`Continuation` is a pure, non-persistent projection from the schema-version-`3` result and current
authoritative facts. The result preserves `state` and `required_gaps`, exposes singular
`next_action` and `user_decision_required`, and derives `continuation` as exactly one of `continue`,
`await-user`, `blocked`, or `done`. `missing_facts_or_evidence` derives from `required_gaps` only
for an `unknown` verdict. Continuation never becomes a second lifecycle state.

### Model Promotion

A `contradiction` or `model_gap` means that valid input cannot be reconciled or represented
losslessly. It blocks effects and retirement that depend on the unresolved meaning or authority, not
independently admissible work. Preserve the conflicting scenarios and evidence, promote the smallest
affected model boundary, recompile dependent plans and projections, verify coverage, then absorb or
retire the residue. Do not add an exception, alias, fallback, shim, or parallel truth.
`model_promotion_required` is the explicit blocking outcome while that work remains open.

### Recursive Domain Feedback

Feedback is a product capability for every adopted repository in its own business semantics; ETHOS
self-hosting is one instance. The repository owns its goals, domain models, constraints, success
criteria and authorized judgments. ETHOS connects their sources, accepted intent, effects, evidence
and revision without substituting its own development metrics for business success.

Feedback can correct actual use, methods, governing models, or the understanding of purpose and
assumptions. Evidence can challenge an upper layer, whose revised meaning must then be recompiled
through dependent layers. These are analytical lenses, not four new entities or workflows. Model
Promotion may replace existing abstractions destructively while preserving required meaning and
retiring their superseded consumers. Revised goals or standards require authorized intent alignment,
not silent relaxation to make a result pass.

The feedback mechanism itself remains subject to correction. Closure requires applicable evidence
for its declared claim: technical verification, delivery and business outcomes remain distinct.
Cross-repository learning may propose shared mechanism improvements, but does not transfer another
repository's authority or private business context.

### Derived Measures And Protected Outcomes

A derived countable threshold or gate is evidence for a protected outcome, never the goal. A
protected outcome is the qualitative result an obligation exists to protect; a derived measure is
a count computed from artifacts to approximate it; a direct observation is evidence of the outcome
judged by its consumer's own standard, not by that count. When a qualitative accepted obligation
is carried by a derived countable threshold or gate, the Change design names the protected
outcome, how the measure can diverge from it, and the direct observation; acceptance and review
check both. A passing measure whose direct observation shows the outcome degraded fails the
obligation, and a passing measure does not override a required gate or exact proof. An
authorized revision of the obligation itself is a new intent, not a conflict. Removing,
shortening, or reshaping the content or behavior carrying the protected outcome to meet the count
fails the obligation rather than satisfying it.

## Invalid-State Taxonomy

The invalid-state taxonomy is open, not a closed ontology. Operations may preserve an unknown
signal, but only predicates understood by the selected operation may authorize an effect. At
minimum, these blocking classes remain machine-distinguishable:

```text
unknown_required_fact
ambiguous_authority
stale_binding
contradiction
model_gap
model_promotion_required
```

A new class is admitted by Model Promotion when it preserves a distinction that changes evaluation
or recovery; it is not introduced merely to label history.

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

Cooperating lanes may integrate several contributions or a proved synthesis; competition may select
one or none, and exploration may retain only negative or inconclusive evidence. All-drop never
authorizes destruction of useful results: accept them into their owner or preserve exact recoverable
evidence before retirement. Agents coordinate overlapping owners; exploration's gain, conflict, risk
and proof cost govern capacity, not a fixed queue or winner rule.

### Local Object Authority And Remote Projection

Local Git owns publication objects for zero, one or many declared peers. Each receives the same
selected commit and annotated-tag OIDs; peers never source one another, and no provider may rebuild,
amend or re-sign. One deterministic bounded plan records each effect. Before a peer mutates, recheck
source trust, proof, target policy and old refs; prior success or equality is not fresh authority.
Keep confirmed partial effects, UNKNOWN observations and fresh recovery distinct. A peer temporarily
behind within the declared window is pending, not divergent; beyond it unequal OIDs are divergence.
Local-only success claims no remote or hosted result.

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

1. Is the obligation absent from official OpenSpec, Git, Commitment, TransitionPlan, Attestation,
   and the existing effect adapters?
2. Would deleting the proposed entity make a required invariant mechanically unprovable rather than
   merely less convenient?
3. Does the entity have one bounded owner and an explicit terminal deletion or retention condition?

Failure of any question means the entity is not admitted.

### Documentation, Evidence, And Operational Resources

Documentation follows reader purpose and semantic ownership; the [Docs Registry](docs-registry.md)
owns its entrypoints, directory routes, vocabularies and Decision Records, and the repository
paradigm declares the vocabularies' values. Evidence survives only with a producer, consumer, exact
binding and retention lifecycle. Attestations retain results while a reader can still select them,
custody retains the files they bind until release, Git retains history, and current owners retain
still-valid obligations.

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

Author identity, Git object signature, transport authentication, forge-side verification, hosted CI,
release assets, local proof, and installed runtime readback are independent evidence planes.
Generated commits must use a subject admitted by repository policy. A claim names exactly which
planes were freshly verified; success in one never implies another.

Independent verification is selected by the asserted risk, proof policy, or requested completion
plane. It is not a universal second implementation or a default heavyweight blocker for every
Change. When required, it uses an independent verifier and preserves that plane explicitly; when not
required, its absence cannot invalidate a complete claim on another declared plane.

Public prose, examples, diagrams, architecture projections, and brand assets are views of the same
source meaning. They are accessible and navigable, and they answer to one standard of writing,
fidelity, clarity and elegance (`信、达、雅`), which the [Writing Standard](writing-standard.md)
defines. Visual appeal never permits a second ontology or an unverified completion claim.

## Feedback Intent Preservation

Intent formation separates open, challengeable interpretation of sources, assumptions and trade-offs
from deterministic compilation of accepted meaning and fresh facts into acceptance, proof duties and
plans. The compiler cannot certify natural-language understanding. Source availability, scoped
constraint accounting, accepted interpretation, sufficient checks, observed effects and achieved
goals are separate claims.

Every relevant constraint in a declared source scope is retained, excluded by an authorized decision
or left unresolved. Positive and negative examples challenge the interpretation, including
non-goals, exceptions, environment assumptions and system guarantees. Requiring a winner contradicts
an all-drop source even if self-authored tests pass. Official OpenSpec owns accepted intent; source
maps are rebuildable views. Reading every selected file does not prove that all human constraints
were found or understood.

Conversation and feedback are inputs, not authority by repetition. Later direct human guidance
supersedes earlier guidance only on the same subject. Delegated observations, inferences and
remedies are judged separately. Source, tests, Git, runtime and hosted results establish
implementation facts, never reverse- define intent. Transcripts, host memory, summaries,
classifications and scratch files are non-authorizing context. Recover each distinct obligation, not
every message, and give it exactly one disposition:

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

One official OpenSpec Change owns one bounded intent and its task progress. It is too large when its
open obligations cannot be ordered, reviewed, proved, and closed as one coherent outcome. Split only
when each resulting Change can land a useful semantic outcome without duplicating authority or
progress. Moving an obligation never counts as implementing it.

New intent does not expand an active Change merely because it arrives before closeout. Create
another official Change after the current atomic boundary, or record a non-authorizing Attestation
when only evidence must survive. When a specific prior result is a genuine admission prerequisite,
the current TransitionPlan selects its exact Attestation and fails closed if it is absent.

Concurrency is decided from fresh lane ownership, exact candidate effects, and current conflicts
rather than predicted path globs. Capacity, risk, overlap, and proof cost may inform the decision,
but no queue, mutable program state, parallel task list, dependency ledger, or lifecycle database
selects current work. Integration remains a short exact-CAS boundary.

## Projection Homomorphism

A projection is homomorphic only when it preserves the source assertion's identity, subject,
predicate, scope, plane, bindings, validity, provenance, and absence reason. It may reduce
presentation, but must not invent authority, conceal a required gap, or reverse-own its source.
External observations enter the kernel as Facts or Attestations with their verifier and validity
boundary; their rendered dashboards, indexes, and command output remain projections.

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
16. A derived measure is evidence for its protected outcome, never the goal.
