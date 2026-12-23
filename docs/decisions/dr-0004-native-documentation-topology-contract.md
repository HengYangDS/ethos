---
subject: ethos:decision:native-documentation-topology-contract
role: decision
state: canonical
decision_id: DR-0004
decision_status: deprecated
date: 2026-07-08
relations:
  current_owner: ../governance/docs-registry.md
  supersedes:
    - DR-0002
    - DR-0007
  restored_from: dbf01234fa195b84088aa6c3d4ec9d53f8c197c0:docs/decisions/DR-0004-native-documentation-topology-contract.md
---

# DR-0004: Minimal Semantic Documentation Topology Contract

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

Purpose: preserve the historical ruling that introduced a strict physical
documentation kernel. It is no longer a current ETHOS authority and must not
be used to impose a fixed adopter directory layout.

Current owner: [Docs Registry](../governance/docs-registry.md) owns portable
documentation metadata, taxonomy, visible sections, command examples, and plan
discoverability. ETHOS's own repository physical shape is owned by its product
self-audit. No replacement Decision Record was created.

Historical carrier: the documentation topology
(`a74d01910e0ce01850ca1b2e224cf126230bb3a3:docs/history/docs-topology-contract-20260708.md`). See
also: the former decision index
(`dbf01234fa195b84088aa6c3d4ec9d53f8c197c0:docs/decisions/decision-index.md`) and
[DR-0002](dr-0002-documentation-topology-isomorphism-contract.md).

## Record

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

| Field                | Value                                                                                                                                                                                                                                                        |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Decision ID          | DR-0004                                                                                                                                                                                                                                                      |
| Kind                 | governance                                                                                                                                                                                                                                                   |
| Decision Makers      | Repository maintainers through accepted repository instruction; implemented by local ETHOS Work Lane.                                                                                                                                                        |
| Decision Version     | 3                                                                                                                                                                                                                                                            |
| Decision Change Date | 2026-07-27                                                                                                                                                                                                                                                   |
| Record Review Date   | 2026-10-08                                                                                                                                                                                                                                                   |
| Supersedes           | DR-0002, DR-0007                                                                                                                                                                                                                                             |
| Superseded By        | None                                                                                                                                                                                                                                                         |
| Depends On           | None                                                                                                                                                                                                                                                         |
| Scope                | The historical physical documentation topology contract used by ETHOS and selected governed repositories.                                                                                                                                                    |
| Boundary             | Owned one strict docs kernel and rejected lifecycle state as physical topology; did not make documentation a bootstrap prerequisite.                                                                                                                         |
| Context              | `docs/current/` and `docs/future/` encoded lifecycle state as directory structure, while full adoption scaffolding confused optional capability readiness with repository binding.                                                                           |
| Decision             | When the historical docs-topology capability was executed, require one repository-form-invariant kernel and reject `current` and `future` as roots or state values. the adopt command wrote only `.ethos/profile.toml` and did not activate that capability. |
| Consequences         | Product and adopter repositories could add domain roots, but no compatibility exception or alternate kernel existed. Missing docs carriers blocked only explicit docs-topology or attested transition proof, not default adoption proof.                     |
| Proof or Evidence    | Historical focused topology tests and historical HEAD-bound proof execution. These are retained as record context, not as current commands or gates.                                                                                                         |
| Revisit Trigger      | Reopen only if a future authority establishes a stronger documentation contract that cannot be expressed by portable registry semantics and ETHOS self-audit.                                                                                                |

## Context

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

The historical product encoded documentation discoverability through one fixed
directory kernel. That improved predictability but incorrectly made an ETHOS
product layout a portable adopter requirement.

## Decision

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

Retire the fixed-path adopter contract. Portable metadata, taxonomy,
discoverability, and examples belong to the Docs Registry; ETHOS alone audits
its product-specific physical layout.

## Historical Decision

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

The historical strict kernel was:

- `docs/README.md` for navigation;
- `docs/decisions/` for durable rulings;
- `docs/evidence/` for curated proof summaries;
- `docs/history/` for retired rationale and archival logs;
- `docs/reference/` for stable vocabulary and references.

This was semantic isomorphism, not a product-layout clone. Product or adopter
extension roots remained domain-owned and optional. ETHOS product extensions
included `docs/architecture/`, `docs/concepts/`, `docs/governance/`,
`docs/plans/`, `docs/research/`, and `docs/start/`; they were not part of
the required kernel.

`current` and `future` were forbidden documentation roots and state values.
There was no profile compatibility policy, mapped status vocabulary, migration
exception, shim, or alternate kernel. Governed lifecycle state used explicit
metadata plus repository evidence.

Adoption bound a repository through `.ethos/profile.toml` only. The
historical docs-topology command or attested transition proof activated the
strict requirements; bootstrap did not create or claim them.

## Supersession Boundary

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

The historical fixed-path contract was retired because it conflated a portable
semantic registry with ETHOS's own physical product layout. The current model
keeps the reusable semantic contract portable and lets ETHOS self-audit its own
product documentation separately. Older records may cite this record as
historical context, but current design and implementation must cite the Docs
Registry and the ETHOS repository self-audit instead.

## Invariants

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

- Documentation metadata and discoverability remain machine-checkable.
- Adopter physical layout remains adopter-owned.
- Lifecycle state is not encoded in directory names.

## Alternatives Considered

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

| Option                                                  | Verdict              | Pros                                                                   | Cons                                                                  | Decision basis                                                                |
| ------------------------------------------------------- | -------------------- | ---------------------------------------------------------------------- | --------------------------------------------------------------------- | ----------------------------------------------------------------------------- |
| Strict fixed-path documentation kernel                  | superseded           | Enables simple path-set validation.                                    | Conflates portable semantics with ETHOS product layout.               | It fails the portability boundary.                                            |
| Lifecycle-shaped `current` and `future` directories     | rejected             | Appears visually direct.                                               | Competes with Git, metadata, and evidence for state authority.        | It creates an ambiguous second state model.                                   |
| Portable Docs Registry plus ETHOS repository self-audit | selected replacement | Preserves semantic checks while allowing subject-native physical form. | Requires metadata and registry validation rather than one fixed tree. | It keeps portable semantics and product-specific topology in separate owners. |

## Selected Approach And Rationale

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

Retain this record as historical evidence and use the portable Docs Registry as
the current semantic owner. ETHOS audits its own physical form separately.

## Consequences

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

The fixed-path adopter requirement is retired. Current readers must use registry
semantics and must not infer current authority from this historical record.

## Proof Or Evidence

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

- [Docs Registry](../governance/docs-registry.md)
- Terminal-convergence portable documentation scenarios.

## Revisit Trigger

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

Reopen only if a real adopter requirement cannot be represented by registry
semantics without semantic loss.

## Decision Change Ledger

> Deprecated on 2026-07-29: the [Docs Registry](../governance/docs-registry.md) replaced the fixed
> layout. This record no longer governs.

| Version | Date       | Change                                   | Reason                                               | Evidence                                 |
| ------- | ---------- | ---------------------------------------- | ---------------------------------------------------- | ---------------------------------------- |
| 3       | 2026-07-27 | Superseded fixed-path ownership          | Restore adopter portability                          | Docs Registry cutover                    |
| 4       | 2026-07-28 | Added explicit supersession alternatives | Prevent historical topology from regaining authority | Terminal-convergence decision discipline |
