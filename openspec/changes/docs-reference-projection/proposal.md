# Proposal

## Why

The requirement "Cyclopts And API Own Interface Semantics" in `command-plane` says that generated
docs derive from the same operation declaration as the CLI, but no generated reference exists. The
only command reference, [`command-plane.md`](../../../docs/reference/command-plane.md), is written
by hand and covers part of the catalog: the hidden groups `lane`, `hook` and `release`, which agents
run most, have no complete page. This is row C6 of the documentation plan D-99, which this lane
starts now because nothing holds it: it refuses nothing, so the freeze from `0.2.0-beta.11` admits
it.

## What Changes

- `docs/reference/commands.md` is generated from the whole command tree by Cyclopts' own
  `App.generate_docs`, the hidden groups included. One function in the CLI surface renders it under
  the page's title and purpose line; the same function writes the page and checks it.
- An architecture test compares the committed page with a fresh rendering and names the command that
  writes it, so a catalog change without the page fails within seconds of the kit's architecture
  run.
- `.gitattributes` marks the page `linguist-generated`, which makes it a received path: the
  formatters, the Markdown lint and the prose gate already leave such a path to its producer. The
  docs registry and `ethos status` learn the same: they read only the pages that the attributes
  leave authored, so the generated page needs no front matter and is not held to the page-length
  ceiling, which the quality requirement already lifts from declared generated output.
- The reference index and the command-plane page link to it.
- The product design contract gains the construction principle that the product line handed to the
  documentation line: ETHOS judges only what it can judge whole and never re-enacts another tool's
  judgment; a false gap is acceptable and a false pass is not.
- Three wording repairs left from C7: the guides index's "The four below", the documentation root's
  taxonomy sentence, and a repository-hygiene test's sample path under the retired `concepts/`.

Not in this Change: removing from `command-plane.md` the rows that the generated page now carries.
Its tables also state read and effect boundaries that the command help does not render, so each row
is checked against the catalog before it goes, in a later Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `command-plane`: the requirement "Cyclopts And API Own Interface Semantics" gains the scenario of
  the generated command reference.
- `repository-paradigm`: the requirement "Received paths are not authored inputs" names the docs
  registry among the readers that leave a received path alone, with its scenario.

## Impact

- `src/ethos/surface/cli/reference.py` (new, small), `docs/reference/commands.md` (generated),
  `tests/architecture/test_command_reference.py` (new), `.gitattributes`.
- The docs registry's page list: `src/ethos/adapters/repo/git_attributes.py`,
  `src/ethos/application/docs_registry.py`, `src/ethos/domain/status.py`, and the docs-registry
  input statement in `src/ethos/contracts/gate-inputs.toml`; one test in
  `tests/unit/governance/validation/test_markdown_length.py`.
- Documentation: `docs/reference/README.md`, `docs/reference/command-plane.md`,
  `docs/governance/product-design-contract.md`, `docs/guides/README.md`, `docs/README.md`.
- `tests/architecture/test_repository_hygiene.py` (one sample path).
