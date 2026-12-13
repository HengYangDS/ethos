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
  `App.generate_docs`, the hidden groups included. One function in the CLI surface renders it, with
  the page's front matter, title and purpose line; the same function writes the page and checks it.
- An architecture test compares the committed page with a fresh rendering and names the command that
  writes it, so a catalog change without the page fails within seconds of the kit's architecture
  run.
- The format-selection policy marks the page as generator-owned, so the Markdown formatters and the
  Markdown lint leave its bytes to the generator.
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

## Impact

- `src/ethos/surface/cli/reference.py` (new, small), `docs/reference/commands.md` (generated),
  `tests/architecture/test_command_reference.py` (new),
  `.config/checks/format-selection/policy.toml`.
- Documentation: `docs/reference/README.md`, `docs/reference/command-plane.md`,
  `docs/governance/product-design-contract.md`, `docs/guides/README.md`, `docs/README.md`.
- `tests/architecture/test_repository_hygiene.py` (one sample path).
