---
subject: ethos:decision:documentation-portability
role: decision
state: canonical
decision_id: DR-0011
decision_status: accepted
date: 2026-09-02
relations:
  current_owner: ../governance/docs-registry.md
  updated_by:
    - DR-0027
    - DR-0031
---

# DR-0011: Documentation Portability

Purpose: preserve why portable documentation governance standardizes meaning
and discovery without standardizing every repository's physical tree.

See also: [Documentation Root](../README.md),
[Docs Registry](../governance/docs-registry.md), and the historical topology contract of 2026-07-08
at `a74d01910e0ce01850ca1b2e224cf126230bb3a3:docs/history/docs-topology-contract-20260708.md`.

## Context

An earlier ETHOS design required every governed repository to reproduce one
fixed documentation kernel, including directory-local indexes and lifecycle
shaped paths. That made path equality stand in for semantic equivalence. It also
created empty directories and marker READMEs in repositories whose native
documentation domains did not need them.

Removing all common structure would create the opposite failure: agents and
tools would have to infer document purpose, authority, and lifecycle from prose
or repository-specific convention. The portable obligation is therefore
semantic discovery, not a cloned directory tree.

## Decision

Portable documentation governance consists of one profile-declared docs root plus the `subject`,
`role`, `state`, and `relations` metadata understood by the Docs Registry. Each repository chooses
the physical structure that truthfully expresses its own subject domains. (Added to by
[DR-0027](dr-0027-common-semantic-structure.md).) ETHOS may therefore retain a `docs/decisions/`
boundary without requiring an adopter to copy it. (Replaced by
[DR-0031](dr-0031-decision-record-form.md).)

Lifecycle state is metadata, not a `current/` or `future/` directory. A README
exists only when it owns real navigation or a directory boundary; it is not a
marker. ETHOS audits its own physical documentation shape as a product concern,
while the portable registry audits adopter meaning and discoverability.

## Alternatives Rejected

- **One fixed tree for every repository:** rejected because path equality does
  not prove semantic equivalence and forces empty or misleading carriers.
- **No shared documentation contract:** rejected because readers would again
  depend on memory, prose conventions, or repository-specific heuristics.
- **Lifecycle directories such as `current/` and `future/`:** rejected because
  they duplicate Git and document metadata as mutable state authorities.

## Consequences and Boundary

- A repository can reorganize documents without changing their semantic
  identities, provided the profile root, metadata, and links remain coherent.
- ETHOS cannot reject an adopter merely because it lacks ETHOS-specific roots such as
  `architecture/` or `decisions/`. (Added to by [DR-0027](dr-0027-common-semantic-structure.md).)
- Physical-layout regressions in ETHOS remain valid product defects, but they do not silently become
  adopter requirements. (Added to by [DR-0027](dr-0027-common-semantic-structure.md).)
- Empty directories, duplicate indexes, and marker-only READMEs have no
  portability value and are deleted.

## Evidence and Revisit

- [Docs Registry](../governance/docs-registry.md) defines the current portable
  metadata and directory-entrypoint rules.
- `src/ethos/repository/registry/docs/registry.py` resolves the profile-declared
  root and builds the semantic registry.
- `tests/unit/governance/test_docs_health.py` proves custom docs roots and
  repository-native layouts without requiring ETHOS's physical tree.
- The historical topology contract of 2026-07-08 sits at
  `a74d01910e0ce01850ca1b2e224cf126230bb3a3:docs/history/docs-topology-contract-20260708.md`; it
  preserves the superseded fixed-tree context without making it current.

Revisit if a real adopter demonstrates that profile-rooted metadata and native
links cannot provide deterministic discovery. Retire this record when the Docs
Registry's current owner itself preserves this decision's rejected alternatives,
consequences, and revisit trigger without becoming a second physical topology
authority.
