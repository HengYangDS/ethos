---
subject: ethos:adoption-contract
role: policy
state: canonical
relations:
  canonical_for: bindings, proof selection, configuration, product surface and first hour
---

# Adoption Contract

Purpose: own what a repository meets when it adopts ETHOS and works under it: what each binding
names and how proof selects its inputs, where configuration lives, the public product surface with
its continuation and launch rules, and the first hour of use. It is part of the
[Product Design Contract](product-design-contract.md), whose kernel and invariants it applies. Each
section keeps the scope it had there: Binding Taxonomy and Configuration Boundaries under
[Git-Native Repository Substrate](product-design-contract.md#git-native-repository-substrate), and
First-Hour UX under
[Isomorphic Adopter Governance](product-design-contract.md#isomorphic-adopter-governance).

See also: [Recovery Contract](recovery-contract.md) and
[Command Plane](../reference/command-plane.md).

## Binding Taxonomy

Hard bindings name subject, predicate, scope, validity and expected Git state; mandatory bindings
name profile-selected obligations; optional bindings name native capabilities or explicit absence.
None transfers authority between proof planes. Admission binds exact Commitment and fresh Facts
before conflicts; historical Attestations remain queryable until their lifetime ends, without
invalidating another input. Proof selects predicate, Commitment, commit, tree, policy, verifier and
plane; newer transport, worktree or ref receipts cannot substitute.

## Configuration Boundaries

Repository source owns behavior, `system/` machine contracts, tool-named `.config/checks/<owner>/`
native inputs and provider files provider syntax. The packaged `system/gates.toml` holds the
obligations ETHOS owns for every repository; each repository, ETHOS included, declares its own gates
in its profile or in the registry file its profile names. Native configs and locks own tool policy
and versions. Projections link rather than copy.

## First-Hour UX

The first hour starts with one bounded reader. `status` exposes facts, authority, gaps, coordination
signals, and one continuation without minting truth. The user or agent executes only the selected
action, then re-observes. `adopt` binds an external repository through an explicit, reviewable plan,
initializes and verifies OpenSpec for mutation-capable use, and does not create a parallel
lifecycle. Hidden lane and hook operations support admission only.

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

Continuation coordinates are typed by route: an execution session, execution cell, and thread
operation are not interchangeable. A long mutation writes its deterministic receipt before the
effect and reports whether the child process is still live, whether mutation occurred, and the sole
safe continuation. An unsupported capability, wrong continuation route, and provider finalization
failure remain distinct; an observation failure never invites replay of a possibly completed
mutation. CLI examples use named arguments wherever a positional value could be parsed as an option.

ETHOS starts a repository-declared command without confining it: the launch path resolves its first
word, and its child inherits the launch environment. Failure evidence preserves the resolved binary,
argv, cwd, redacted effective path, actor, exit status, stdout, stderr, and receipt path. Automated
operation never opens an interactive password or credential prompt; unavailable non-interactive
authority blocks before effect and returns one actionable command.
