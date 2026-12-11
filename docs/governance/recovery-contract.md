---
subject: ethos:recovery-contract
role: policy
state: canonical
relations:
  canonical_for: runtime, state and supply authority, maintainer recovery and materiality
---

# Recovery Contract

Purpose: own how the selected runtime, its state and its dependency supply stay exact, current and
recoverable; how a maintainer escapes when the governor itself is inconsistent; and which changes
are material enough to need an official Change. It is part of the
[Product Design Contract](product-design-contract.md), whose kernel and invariants it applies. Both
sections were subsections of the contract's
[Isomorphic Adopter Governance](product-design-contract.md#isomorphic-adopter-governance) and keep
the scope they had there.

See also: [Adoption Contract](adoption-contract.md) and
[Operational Roots](../reference/operational-roots.md).

## Runtime And State Authority

Product and distribution versions, source commit/tree, package and runtime digests, repository role
and installed selection are distinct identities. A released version never names different bytes.
Public version and status expose the selected identities, including the embedded OpenSpec version.

Runtime activation preflights the complete offline closure and state schema, stages a public
migration or safe reset, verifies a new immutable generation, then switches the selector and rebinds
hooks. Failure restores selector, hooks and state to their exact pre-state; later reclamation
failure does not undo a successful activation. Product supply and repository toolchains remain
distinct.

One runtime owner reclaims only exact owned generations after fresh selected runtime, configuration,
native process and interpreter-binding observations. Each deletion rechecks dependencies and
directory identity under the selector fence. Unknown observations defer deletion; results
distinguish removed, retained and deferred resources. Historical provenance alone does not retain an
executable, and recovery uses the current selected runtime rather than replaying a historical path.
Retry starts from fresh facts; permission repair stays inside owned generations. The selector lock
coordinates runtime actors, not uncooperative same-user processes or external configuration writes.

Each dependency and embedded tool has one native declaration owner; locks and consumers project it.
Release freshness checks the publisher's stable channel, version and embedded bytes across
production, build, development, package-manager, interpreter, CI Action and container supply. A
`latest` label, non-prerelease spelling or current wrapper cannot alone establish stability.
Observations bind source, time, selected version and immutable artifact; regenerated locks and
hashes must agree with the resolved closure, executed environment, built package, installed runtime
and provider projection. Proof never resolves floating versions or treats compatibility testing as
current default selection.

Incompatible dependencies, absent stable releases and unobservable publishers remain explicit gaps.
Repair or replace the owner rather than forcing a transitive override or retaining an older preview
by default. A requested exception needs explicit user approval and an exit condition; it never
satisfies the latest-stable claim. Acceptance requires compatible quality evidence and immutable
installed readback, not lock agreement alone.

## Bounded Maintainer Recovery

Normal governance must remain escapable when the governor itself is inconsistent. A maintainer
break-glass transition is admitted only with an exact object, path, or ref scope; current
preconditions; explicit reason; non-interactive authority; deterministic receipt; and mandatory
post-effect observation and re-entry. It cannot become a permanent hook bypass, wildcard permission,
or substitute for repairing the product owner.

Materiality is positive and semantic. Architecture, policy, behavior, and durable user contracts
require an official Change. A factual correction to a projection may use a lean maintainer path only
when fresh comparison proves that it changes no product semantics, acceptance, or executable policy;
that path is still exact, reviewed, auditable, and Attested.
