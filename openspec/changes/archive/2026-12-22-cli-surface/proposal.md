# Proposal

## Why

The product design contract's `Screen Surface` section states what a command writes to the screen,
how its machine document is formed and that the exit status tells success from failure. It says
nothing about how a command presents its command line: where help goes and what it exits with,
how a usage error reads, or how a command answers `--version`. Surveyed across the governed
repositories on 2026-12-21, the parsers split between Cyclopts (ETHOS, di-effect, dmgr,
openai-responses-proxy), argparse (data-department-recruitment, local-models, filmkit,
rethinking-work, web-ingestion-benchmark, toolchain-management), cobra (aigw-cli) and commander
(architecture-publisher), each with its own help layout and error text.

On 2026-12-21 the owner asked whether governed repositories' logs should use structlog + rich and
their command lines Cyclopts, with the same question for other languages, and agreed to one
contract standard stated as observable behaviour with per-language reference implementations as
recommendations (R-66). This Change adds that standard and the guidance; it changes no verdict.

## What Changes

- `docs/governance/product-design-contract.md` gains `## CLI Surface` after `## Screen Surface`:
  `--help` and `-h` print help to standard output and exit 0; a usage error writes its reason to
  standard error and exits 2, with the refusal document on standard output under `--json`; each
  installed command answers `--version` with `<name> <version>` from the package's version source
  on standard output and exits 0; help is derived from the declaration that parses the arguments;
  `--json`, colour and diagnostics follow `Screen Surface`.
- `src/ethos/contracts/paradigm/paradigm.toml` adds `cli-surface` to
  `documents.design_owner.required_anchors`, so the existing design-integrity check keeps the
  section; `tests/unit/contracts/test_repository_paradigm.py` names the new tuple.
- `src/ethos/resources/skills/ethos-repository-work/SKILL.md` names `CLI Surface` and the
  per-language reference implementations as recommendations, configured to meet the contract
  (Python Cyclopts with structlog on `logging` and rich; Go cobra with `log/slog` and lipgloss;
  Rust clap with tracing and owo-colors or comfy-table; Node commander or clipanion with pino or
  consola, chalk or picocolors, and `@clack/prompts`).
- `CHANGELOG.md` records the section, its `cli-surface` anchor and the guidance under
  `Unreleased`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The Change is contract text, one anchor and one guidance sentence; no gate, obligation or
reported verdict changes.

## Impact

- `docs/governance/product-design-contract.md`: the new section.
- `src/ethos/contracts/paradigm/paradigm.toml` and
  `tests/unit/contracts/test_repository_paradigm.py`: the anchor tuple.
- `src/ethos/resources/skills/ethos-repository-work/SKILL.md`: one guidance paragraph.
- `CHANGELOG.md`: one `Unreleased` bullet.
- Out of scope: a gate or reporting obligation for the CLI surface, a conversion of existing
  argparse command lines, and changes in any other governed repository.
