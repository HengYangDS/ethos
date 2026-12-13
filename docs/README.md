---
subject: docs:root
role: index
state: canonical
relations: {}
---

# ETHOS Documentation

Status: canonical.

Purpose: provide the one documentation entrypoint and show where ETHOS's documentation sits in the
role homes that every governed repository's documentation home shares.

See also: [Quickstart](guides/quickstart.md),
[Product Design Contract](governance/product-design-contract.md),
[Terminal Governance Product Design](plans/terminal-governance-product-design.md),
and [Command Plane](reference/command-plane.md).

## Start Here

| Need                              | Read                                                                              |
| --------------------------------- | --------------------------------------------------------------------------------- |
| First governed change             | [Quickstart](guides/quickstart.md)                                                |
| Current product meaning           | [Product Design Contract](governance/product-design-contract.md)                  |
| Remaining convergence work        | [Terminal Governance Product Design](plans/terminal-governance-product-design.md) |
| Public commands                   | [Command Plane](reference/command-plane.md)                                       |
| Agent entry                       | [AGENTS.md](../AGENTS.md) and [Rules](../rules/README.md)                         |
| Architecture and adoption         | [Architecture](architecture/README.md)                                            |
| Engineering foundation evaluation | [Research](research/README.md)                                                    |
| Durable decisions                 | [Decisions](decisions/README.md)                                                  |

## Role Homes

The first-level directories of every governed repository's documentation home are role homes,
recorded in [DR-0042](decisions/dr-0042-seven-role-homes.md) and declared by the repository
paradigm; the [Docs Registry](governance/docs-registry.md#page-state-role-homes-and-language-variants)
says what they mean and that no gate reads them yet. ETHOS has pages in all seven:

| Home            | Holds in ETHOS                                                                                     |
| --------------- | -------------------------------------------------------------------------------------------------- |
| `governance/`   | The product design contract, the documentation contract and explanations of governance mechanisms. |
| `architecture/` | Product architecture and contract explanations.                                                    |
| `reference/`    | Stable vocabulary, boundaries, and governance references.                                          |
| `guides/`       | Onboarding and task guides.                                                                        |
| `decisions/`    | Durable reasons for accepted, irreducible cross-Change choices; never runtime authority.           |
| `research/`     | Engineering foundation evaluation and change-surface research.                                     |
| `plans/`        | The terminal plan.                                                                                 |

One native input sits outside the role homes and is not a page: `_meta/taxonomy.toml`, which the
Docs Registry reads, where a `[states]` table would replace the declared states and a `[roles]`
table would extend the declared roles. ETHOS's file holds neither, so its states and roles are the
repository paradigm's `[documents]` declaration. The file stays at the path the tool fixes today and
moves in the Change that [DR-0027](decisions/dr-0027-common-semantic-structure.md) names for the
taxonomy.

Additional routes: [Governance](governance/README.md) and [Reference](reference/README.md). The sole
terminal plan is linked directly above; it needs no intermediate index.

Truth state is document metadata, not path topology. Express lifecycle with a front matter `state`
from the repository paradigm's declared states, never one of its reserved values, and do not create
documentation roots named after a reserved value.

Below the role homes each repository keeps its own subjects. An adopter uses its profile-declared
documentation root and the portable Docs Registry contract.
