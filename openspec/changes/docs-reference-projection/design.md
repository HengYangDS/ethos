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
`generate_docs(include_hidden=True, heading_level=2)` and puts the title and the purpose line above
it; `python -m ethos.surface.cli.reference <path>` writes it. The architecture test renders the page
in a fresh interpreter and compares it with the committed page: Cyclopts lists commands in the order
they were registered, and other tests in the same process register single words first. Alternatives:

- A projection kind of `projections.py`, compiled like the CUE pipelines. Rejected: admission would
  have to render code-derived output, which means running the proposed code, and the repository
  layer cannot import the surface. This is where an adopter-facing command reference would join
  later, once a projection can name a native renderer.
- A new gate. Rejected: during the freeze a new gate is a new rule, while a test of ETHOS's own
  repository is not; the kit's architecture run reports drift before a commit.

**D3. The page is a received path.** `.gitattributes` marks it `linguist-generated`. The accepted
requirement "Received paths are not authored inputs" already keeps such a path from `lane format`
and from the source-format, Markdown, prose and configuration gates, so Prettier does not rewrite
Cyclopts' bullets and Vale does not judge its headings, which name the program `ethos` as it is
typed. Rejected: an ownership row with `mutation_policy = "generator-only"` in
`.config/checks/format-selection/policy.toml`, with a Vale section beside it. That policy ships
verbatim and judges every adopter, so a row that names ETHOS's own page would exempt the same path
in any adopter's tree: a false pass.

**D5. The page-length ceiling skips a received page; every other registry check reads it.** The
quality requirement "Current Markdown stays within one navigable topic" bounds hand-authored pages
and leaves declared generated output to its own checks, and the attribute mark is that declaration.
The mark is read as the authored selection of the format, Markdown and prose gates reads it, with
`worktree_received_paths`: only the `.gitattributes` files bound to the head count, so a mark in the
Git directory's own attributes, a configured attributes file or the host's case rule lifts nothing,
and the ceiling never lifts from a page those gates judge as authored. The docs-registry gate and
the repository audit that `ethos prove`, `ethos land` and the `repository-audit` gate run both pass
that reading to `docs_health_report`, so they give one answer (`ethos status` reports the paradigm
and runs neither); the input statement names `.gitattributes`. Only a page in the registry, under
the documentation root, leaves the ceiling: a marked page elsewhere, such as an active Change
artifact, stays bounded as its own scenario requires. The registry reads such a page before the
length check and refuses it when it is a symbolic link (`docs_source_unavailable`) or not UTF-8
(`docs_metadata_invalid`); the length check only stops counting its lines. The page keeps its
registry front matter, so the registry still judges its metadata, title, command examples and links.
Rejected:

- Taking received pages out of the registry's page list. The first form of this Change did that,
  and the independent review showed the cost: a line such as `docs/** linguist-generated` would
  empty the registry and pass it, and a shipped generated page would lose its installed-navigation
  check. That is a false pass, which the principle this Change writes forbids.
- Splitting the page per command group to stay under the ceiling. The `lane` group alone renders
  516 nonblank lines, so the split would cut a group into numbered fragments, which the same
  requirement refuses as progressive disclosure.

The page stays out of the installed documentation: the installed CLI's `--help` renders the same
tree for its own version, so `command-plane.md`, which ships, links it with the `source-only` title.
The change only removes gaps, so the freeze admits it.

## Risks / Trade-offs

- [Cyclopts 5.7.3 to 5.7.6 start a command's usage line with the running program's name and replace
  only its first word] → under `python -m` the rest of that name entered every usage line, so the
  page differed by launcher. `render()` names the program `ethos` while the tree renders and
  restores the name after; the workaround leaves when Cyclopts names the usage by the command's path
  alone.
- [A Cyclopts upgrade changes the rendering] → the architecture test fails on the upgrade lane, and
  regenerating the page is the repair.
- [The page is large (about 980 nonblank lines)] → it is generated and received; readers reach it
  from the reference index, and `command-plane.md` keeps the semantic explanations.
- [A hand-written page marked `linguist-generated` escapes the length ceiling] → it escapes nothing
  else: its metadata, title, examples and links are still judged, and the same mark already takes
  it out of the format, Markdown and prose gates; marking a page is a reviewed change to
  `.gitattributes`.
- [The repository audit now reads the bound marks] → `ethos prove`, `ethos land` and publication's
  audit call the reading, and a Git failure in it keeps Git's own error, as it already does in the
  Markdown gate's selection (the reading runs `git check-attr --source`; this host's Git is 2.56).
  The other readers of `received_paths` keep local state until the draft Change
  `local-git-state-binding`.
