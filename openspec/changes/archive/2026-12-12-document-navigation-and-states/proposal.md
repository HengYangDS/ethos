# Proposal

## Why

Machines and readers bind to facts a retitle or a relabel breaks silently. `repository_context` cuts
nine reader roles out of five documents by exact heading title, so a renamed heading empties a
reader's guidance without any check failing. A page's `state` mixes its life stage with a claim of
subject ownership (`relations.canonical_for`), and that key claims normativity where the Product
Design Contract's links are the one owner. Plan discoverability is a hand-kept index that the
registry can derive from the front matter it already reads.

## What Changes

- The paradigm declares each reader role with the whole page it reads (`[[documents.reader]]`),
  keeps the nine role names as the external contract, adds `writing`, and `repository_context`
  emits one digest-bound row per declaration row with `nonblank_lines` instead of heading-derived
  `sections`. **BREAKING**: the agent-guidance payload no longer carries `sections`.
- The declared page states become the lifecycle `canonical` and `archived`. `active`, `planned`,
  `experimental` and `superseded` join a departing list, each naming the lifecycle state its page
  takes on (`superseded` records history, so it becomes `archived`): two new paradigm obligations
  report each page that still uses one, and the values stay admitted. After 0.2.0 the rows are
  removed from reporting and the values stop being admitted. This Change changes no verdict.
- `canonical_for` retires: 34 pages lose the key, design integrity requires `state: canonical` for
  the design owner and for each projection, and the contract's links are the only claim of
  normativity.
- `docs/plans` discoverability stops being a hand-kept index: `plan_index_gaps` and the portable
  promise that names it are removed, and a plan is found by its declared role and state.
- `lane repair-paradigm` previews and rewrites a page's state and its visible `Status:` paragraph,
  and removes a retired relation, so ETHOS's own tree migrates through the mechanism adopters get.

Not breaking for adopters: the departing states remain admitted and every gate's verdict on every
repository is unchanged in this Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: `[documents]` declares the reader roles with their whole pages, the
  lifecycle states and the departing states; the docs gates admit the departing values and two
  reporting obligations name them.

## Impact

- `src/ethos/contracts/paradigm/declaration.py` and `src/ethos/contracts/paradigm/paradigm.toml`.
- `src/ethos/repository/context.py`, and the packaged guidance
  `src/ethos/resources/skills/ethos-repository-work/SKILL.md`.
- `src/ethos/repository/registry/docs/registry.py` and `health.py`.
- `src/ethos/repository/design/integrity.py`.
- `src/ethos/repository/paradigm/documents.py` and `repair.py`.
- ETHOS's own `docs/**` front matter and `Status:` paragraphs through the repair preview, and
  `docs/_meta/taxonomy.toml`.
- `docs/governance/docs-registry.md` and `CHANGELOG.md`.
- Tests for the declaration and its refusals, each reader, the repair and ETHOS's own tree.
