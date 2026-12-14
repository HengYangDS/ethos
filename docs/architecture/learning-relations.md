---
subject: ethos:learning-relations
role: explanation
state: canonical
relations:
  projects:
    - ../governance/product-design-contract.md#recursive-domain-feedback
    - ../governance/product-design-contract.md#change-relations-and-learning
---

# Learning And Change Relations

Status: explanatory projection.

Purpose: explain how useful learning survives session loss and remains reusable
without a parallel lifecycle authority.

See also: [Product Design Contract](../governance/product-design-contract.md),
[Carrier Boundaries](../governance/docs-registry.md#semantic-authority-and-carrier-boundaries) and
[Command Plane](../reference/command-plane.md).

Active research questions, experiment procedures, and declared dependencies remain
in official OpenSpec proposal, design, spec, task, or configuration artifacts. Observations,
judgments, proofs, and effects belong to content-addressed Attestations. Any
multi-change view is derived from official artifacts, Git history, current
Facts, and selected Attestations.

There is no separate ledger, mutable program state, step/closeout database, CEL
plane, or command family for this purpose. Historical ledgers and records remain
immutable bytes and cannot participate in a current verdict.

Current progress comes only from the selected active Change's official
`tasks.md`. A derived relation view may explain ordering but cannot select work,
mutate task state, or make archive bytes current.

`ethos status --json` projects current lifecycle gaps. `ethos prove --full
--json` evaluates the configured local proof plan. `ethos land --json` and
`ethos publish --json` consume their own current readiness facts.

A research statement or dependency relation is not proof by itself. An accepted
result remains bound to the compiled Commitment, exact HEAD, TransitionPlan,
evidence, and Attestation verdict.

## Recursive Feedback In Each Repository

The [product contract](../governance/product-design-contract.md#recursive-domain-feedback)
owns this capability. Self-hosted quality improvement and adopted-domain
improvement follow the same protocol without sharing business authority.

| Lens                    | Question                                                                        | Existing carrier to revise                                         |
| ----------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------ |
| Actual use              | Does the delivered result satisfy the repository's real need?                   | Domain-owned intent, outcome evidence and user-facing behavior.    |
| Methods                 | Are implementation, tools and procedures effective and economical?              | Implementation, native configuration and applicable Skills.        |
| Governing models        | Do the abstraction, rules and acceptance model preserve necessary distinctions? | The owning model and its executable consumers.                     |
| Purpose and assumptions | Are the problem framing and success criteria still justified?                   | Authorized intent alignment and the repository's product contract. |

A failed implementation is not automatically a model gap. Repeated failure,
incompatible constraints or technically green but ineffective outcomes require
checking that distinction before another local patch. A justified promotion
changes the smallest sufficient upper boundary, migrates its consumers and
verifies both the distinguishing counterexample and retained valid behavior.
The same scrutiny applies to feedback collection, interpretation and judgment.

Domain Skills and observers provide business-specific expertise and evidence.
They do not own goals, completion or repository permissions. Missing or stale
business observations leave that outcome claim open; they need not prevent an
independently admissible source change. A domain failure can propose a shared
ETHOS repair without copying a local parser, metric set or business model into
other repositories. No additional learning ledger is required.

## Coverage Across The Product

The [terminal plan](../plans/terminal-governance-product-design.md) owns scope,
order and exits. These lenses select durable knowledge carriers, not another
plan or a claim that each area is complete.

| Learning subject                                                            | Existing place to change                                                                | Distinguishing evidence                                                                                                |
| --------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Mission, research, interpretation, accepted intent and benefit              | Product contract, bounded OpenSpec intent and domain outcome observer.                  | Original constraints, challenged assumptions and actual-use observations remain distinct.                              |
| Semantic observation, types, module ownership and public/private boundaries | Responsible implementation, native declarations and regression tests.                   | Binding, program point, valid behavior and relevant UNKNOWN survive the public consumer.                               |
| Shared repository structure, documentation and quality floor                | Profile-selected contracts, docs registry, native policy and applicable rules.          | Greenfield and brownfield conformance enforce the common floor without taking business ownership.                      |
| Cooperation, competition, exploration, integration and recovery             | Native effect, resource, selection and recovery owners; necessary immutable receipts.   | Composition, zero/one or multiple selections, all-drop preservation, fresh admission and lost-ack recovery.            |
| Iteration speed, token use and repeated work                                | Owning inventory, preparation, executor, cache and selected procedure.                  | Matched cold/warm/drift workloads; reuse computation, never current permission.                                        |
| Installation, CLI, MCP, SDK, Skills, scaffold and ecosystem                 | Shipped interfaces, resources, native package and capability contracts.                 | Independent install, real consumer use, upgrade, handoff and exit on the declared platforms.                           |
| CI, reports, observability, supply, signing and release                     | Native declarations, lockfiles, shared executor and release/evidence owners.            | Complete same-attempt diagnostics; local, each forge, distribution and installed claims checked separately.            |
| UX, DX, context and reading                                                 | Deep interfaces, canonical docs topics, README navigation and applicable Skills.        | A person or fresh Agent finds sufficient context and acts correctly without loading the old session.                   |
| Tool and framework selection                                                | Attributed research; a necessary stable-numbered Decision Record; the capability owner. | Measured net benefit, limitations and maintenance cost; remove equivalent complexity when replacing it.                |
| Attribution, retention and housekeeping                                     | Native identity, artifact lifecycle and retirement owners.                              | Selected identity repair, bounded growth, liveness-safe and idempotent cleanup; preserved foreign and unique evidence. |
| Architecture and visual communication                                       | Source-bound projection and renderer-owned acceptance.                                  | Visible semantic witnesses, honest current/terminal/optional claims and actual rendering.                              |
| Recursive improvement in ETHOS and adopters                                 | The same feedback contract applied to each repository's domain.                         | Revised methods or models improve outcomes; ineffective feedback safeguards themselves reopen.                         |

One finding need not produce a rule, Skill, document and framework. Strengthen
the smallest effective owner; add a reference only when another reader needs it.
The business-specific lesson stays in its repository. First resolve the native
owner of the failed constraint. Only shared lessons within ETHOS's product
responsibility belong in ETHOS; cross-repository reach does not transfer
workstation, application, installation or authentication ownership. Improve
those existing native owners instead. Promote a shared ETHOS lesson only after
establishing applicability, preserved autonomy and distinguishing evidence for
the claimed scope. Qualify transfer in another relevant domain before claiming
cross-domain effectiveness, not before an independently admissible self-hosting
repair.

## Session-Independent Continuation

The [repository-governance Skill](../../.agents/skills/ethos-repository-governance/SKILL.md)
routes the procedure; [Feedback Closure](../../rules/agents.md#feedback-closure)
owns the boundary. Fresh native status and original selected sources establish
the continuation, not a remembered path or another Agent's identity.

Git preserves prior tracked meaning, not uncommitted work by itself. That
material needs the native handoff/recovery owner. Missing, stale or inaccessible
evidence leaves its claim unproved; uncertain effects cannot be replayed merely
to reconstruct an answer.

Fresh-Agent retrieval and actual-use acceptance remain open. On 2026-10-24
[DR-0016](../decisions/dr-0016-change-closure-scope.md) withdrew them from 0.2.0
with the [feedback closure tasks](../../openspec/changes/archive/2026-10-24-feedback-and-skill-closure/tasks.md#13-feedback-driven-improvement-closure)
and [greenfield-formation tasks](../../openspec/changes/archive/2026-10-24-greenfield-formation/tasks.md)
that held them, until a new Change restores them.
A file, hash, route or structural test establishes access or integrity, not
understanding, changed behavior or the complete product journey.

## Preservation And Retirement

Accepted durable meaning belongs in committed native owners. Preserve necessary
observations with exact bindings and retrieval references; keep raw evidence
only while its current consumer needs it. A compact retained result must not
discard the counterexample, qualifications or required failed receipt.
Duplicate logs, scratch and reproducible output are not automatically permanent
knowledge. Release them through the exact owner after preservation and liveness
checks, not merely because a replacement run passed.

Conversation, external memory, semantic graphs and generated summaries aid
discovery. They cannot become the sole copy of accepted intent or the only route
to useful knowledge. Keep secrets in their native store; retain metadata and
consumer boundaries, not credentials, in reusable knowledge.
