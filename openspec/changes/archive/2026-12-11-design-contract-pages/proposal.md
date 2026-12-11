# Proposal

## Why

The Product Design Contract is one page of 603 lines, at the document ceiling of 500 nonblank
lines, and the product reads it in three slices for three reader tasks: product meaning, adopting a
repository, and recovering its runtime and governance (`src/ethos/repository/context.py`). The
adoption and recovery slices are subsections scattered under two unrelated sections, so a reader
who needs them reads the whole page, and an edit to any part competes with the ceiling of the
others. Most of the page is still wrapped by hand at 80 columns, where the repository's Markdown
now wraps at 100.

The owner accepted on 2026-12-09 that the contract be split by reader task and rewrapped at 100
columns (D-98). Step C2 of the documentation plan, which made the design owner and the required
documents declared data, has landed, so the paradigm's list of required documents changes in one
place. The context reader's paths and the packaging lists are still written by hand and change with
the move.

## What Changes

- The sections that the adoption reader reads (Binding Taxonomy, Configuration Boundaries,
  First-Hour UX) move verbatim to a new page, `docs/governance/adoption-contract.md`; the sections
  that the recovery reader reads (Runtime And State Authority, Bounded Maintainer Recovery) move
  verbatim to `docs/governance/recovery-contract.md`.
- `docs/governance/product-design-contract.md` stays the contract's umbrella under its own name. It
  keeps every other section and every anchor the paradigm requires, and names the two pages as
  owners of their subjects, which under the Docs Registry makes them normative. Each moved section
  keeps the scope it had in the contract.
- All three pages are rewrapped at 100 columns. No sentence changes: every block of the old page is
  in exactly one of the new pages, word for word.
- `CHANGELOG.md` records the split under Unreleased, since `ethos status` reports new source paths
  for two reader roles and the packages ship two more pages.
- The readers move with the text: the context reader names the new pages for the `adoption` and
  `recovery` roles, the wheel and the sdist carry them, the paradigm requires them, and the eight
  links to the moved sections point at their new pages.

Not breaking: the context reader keeps its roles and section names, the umbrella keeps its path and
required anchors, and no repository is asked to change anything.

Out of scope, each a later step of the documentation plan:

- Reading whole pages by a declared role instead of slicing headings, and generated navigation
  (C4).
- Rewording any sentence of the contract, or splitting the product page further.
- The docs outside the contract, except the links and lists that name a moved section or the
  contract's pages.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: a new requirement states that the contract stays one authority across
  its umbrella page and the pages the umbrella names for a reader task; the requirement "Product
  Design Contract" is unchanged.

## Impact

- `docs/governance/product-design-contract.md`, and the new `adoption-contract.md` and
  `recovery-contract.md` beside it; `docs/governance/README.md` lists the pages.
- `src/ethos/repository/context.py`: the `adoption` and `recovery` sources name the new pages.
- `pyproject.toml`: the wheel's force-include map and the sdist's include list carry the pages.
- `src/ethos/contracts/paradigm/paradigm.toml`: the required documents include the pages.
- Links in `CONTRIBUTING.md`, `rules/skills.md`, `system/axioms.md`,
  `docs/reference/operational-roots.md` and `docs/architecture/agent-projections.md`, and the
  comment in `system/surfaces.toml`.
- Tests: the paradigm's required documents, the context reader's pages named by the umbrella, and
  the writing-standard test over every page of the contract.
- `CHANGELOG.md`: one entry under Unreleased.
