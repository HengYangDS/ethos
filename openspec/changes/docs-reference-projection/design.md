# Design

## Context

See proposal.md for why. The CLI builds its commands from the operation catalog
(`src/ethos/contracts/operations/catalog.py`) through one Cyclopts adapter,
`src/ethos/surface/cli/catalog.py`, and builds only the commands under the invoked word unless
`register()` is called with no word. Cyclopts 5.7.3, the locked version, ships `App.generate_docs`
and the `cyclopts generate-docs` command, which render a command tree to Markdown. ETHOS's own
generated outputs use the projection declarations of `src/ethos/repository/policy/projections.py`,
whose pure renderers live in the repository layer; the import contract
(`.config/checks/import-linter/import-linter.toml`) keeps that layer from importing the CLI surface.

## Goals / Non-Goals

**Goals:** one complete command reference that cannot drift from the CLI, produced by the CLI
framework's own generator; the construction principle in the design contract; the three wording
repairs.

**Non-Goals:** a reference for adopters' own CLIs; effects, authorization or exit codes in the
generated page (the command help does not carry them today); trimming `command-plane.md`.

## Decisions

**D1. Cyclopts renders the page.** Surveyed with `tool-survey` on 2026-12-14: no installed Skill,
library entry or agent CLI generates a Python CLI's reference; Cyclopts itself does, through
`App.generate_docs` and `cyclopts generate-docs`. A probe on the accepted head rendered all 47
catalog commands in two seconds, byte-identical across runs; with `include_hidden` it adds the
`lane`, `hook` and `release` groups. A renderer of our own over the catalog data was rejected: it
would be a second presentation of the same declarations beside the CLI's help.

**D2. The renderer lives in the CLI surface and is checked by an architecture test.**
`ethos.surface.cli.reference.render()` builds the whole tree with `register()`, renders it with
`generate_docs(include_hidden=True, heading_level=2)` and prepends the front matter, the title and
the purpose line; `python -m ethos.surface.cli.reference <path>` writes it. The architecture test
compares the committed page with `render()`. Alternatives:

- A projection kind of `projections.py`, compiled like the CUE pipelines. Rejected for now: the
  repository layer cannot import the surface, so the kind would need a native-compiler path through
  patch admission, provenance and repair, and its materials are every catalog module, which the
  declaration's inputs cannot name today. This is where an adopter-facing command reference would
  join later.
- A new gate. Rejected: during the freeze a new gate is a new rule, while a test of ETHOS's own
  repository is not; the kit's architecture run reports drift before a commit.

**D3. The page is generator-owned.** An ownership row in
`.config/checks/format-selection/policy.toml` names the page with `mutation_policy =
"generator-only"`, as the architecture diagram's output is, so Prettier does not rewrite Cyclopts'
bullets. The Markdown lint, the docs registry and Vale still read the page; only Vale's term rule is
off for it, because its headings name the program `ethos` as it is typed.

**D4. The principle goes beside tool adoption.** The paragraph follows the one that ends with tool
adoption in "Construction And Evolution Discipline", because both say how ETHOS relates to other
tools' judgments.

## Risks / Trade-offs

- [Cyclopts 5.7.3 to 5.7.6 start a command's usage line with the running program's name and replace
  only its first word] → under `python -m` the rest of that name entered every usage line, so the
  page differed by launcher. `render()` names the program `ethos` while the tree renders and
  restores the name after; the workaround leaves when Cyclopts names the usage by the command's path
  alone.
- [A Cyclopts upgrade changes the rendering] → the architecture test fails on the upgrade lane, and
  regenerating the page is the repair.
- [The page is large (about 1,300 lines)] → it is generated and generator-owned; readers reach it
  from the reference index, and `command-plane.md` keeps the semantic explanations.
