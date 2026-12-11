# Proposal

## Why

The documentation facts that ETHOS's gates enforce are hard-coded in product source: 19 required
document paths in `src/ethos/repository/audit.py`, four required projections with their seven owner
anchors and the design owner in `src/ethos/repository/design/integrity.py`, the README index
ceiling of 100 nonblank lines in `src/ethos/repository/registry/docs/health.py`, and the metadata
fields, states and roles in `src/ethos/repository/registry/docs/registry.py`. None of them has a
declared owner, so a repository cannot see what it is held to without reading ETHOS's source, and
the plan's later steps cannot move or absorb a required page without a product edit.

The owner decided on 2026-12-10 that the seven first-level documentation directories
(`governance`, `architecture`, `reference`, `guides`, `decisions`, `research`, `plans`) are law for
every governed repository. The paradigm is the carrier that owns the fleet's shared vocabulary, and
it does not hold those names yet. This Change gives them, and the facts above, one declared owner.

## What Changes

- The paradigm's `[documents]` table, which today holds only the decision-record name grammar, gains
  the seven role-home names and the required documents with their required anchors.
- The audit, design-integrity and docs-health gates read those values from the paradigm instead of
  module constants. The declared values are today's values, so no gate changes its verdict on any
  repository.
- The README index ceiling becomes a declared parameter, `size.index_nonblank_lines` (default 100,
  bound 500), beside the page ceiling; the requirement that states it names the parameter.
- The metadata fields every page carries, the states and roles the docs gates accept, and the
  states the state model reserves become declared values; a repository's taxonomy still replaces
  the states and extends the roles, as it does today.

Not breaking: every verdict is unchanged, and no repository is asked to add or move anything. The
role-home names are declared, not enforced: nothing reports a directory outside them in this
Change.

Out of scope, each named by the plan as a later step:

- Reporting or refusing a first-level directory outside the seven role homes (the fleet step of
  `direction-carriers`, after 0.2.0).
- Writing a documentation skeleton during `ethos adopt`, and a language-variant rule.
- Moving or absorbing any page, including the four pages of ETHOS's own tree outside the seven.
- Splitting the Product Design Contract (D-98) and generated navigation.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: the paradigm declares the documentation role homes and the required
  documents; the gates read them from it.
- `repository-governance`: the requirement "A directory README is its index" takes its ceiling from
  the paradigm.

## Impact

- `src/ethos/contracts/paradigm/declaration.py` and `paradigm.toml`: the `[documents]` model, its
  values and one `[[parameter]]` row.
- `src/ethos/repository/audit.py`, `src/ethos/repository/design/integrity.py`,
  `src/ethos/repository/registry/docs/health.py` and
  `src/ethos/repository/registry/docs/registry.py`: constants replaced by reads of the paradigm.
- ETHOS's own `docs/_meta/taxonomy.toml`, `docs/README.md`, `docs/_meta/README.md` and
  `docs/governance/docs-registry.md`: copies of the declared values removed or pointed to it.
- Tests for the model and its refusals, for each reader following the declaration, and for an
  unchanged verdict on ETHOS's own tree.
- Governed repositories: no change in what they are asked for.
