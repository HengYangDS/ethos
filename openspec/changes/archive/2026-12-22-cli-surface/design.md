# Design

## Context

See `proposal.md` — Why. The product design contract
`docs/governance/product-design-contract.md` holds `Screen Surface` since the archived Change
`screen-surface`, kept by its anchor `screen-surface` in
`documents.design_owner.required_anchors` of `src/ethos/contracts/paradigm/paradigm.toml`. The
repository-work skill `src/ethos/resources/skills/ethos-repository-work/SKILL.md` already names
that section at its status step. Under the 0.2.0 freeze (DR-0029 R14, DR-0035) a rule that
enters in the reporting state and changes no verdict is not a new rule of the freeze; this
Change adds no gate and no gap.

A read-only probe on 2026-12-21 12:00 recorded the installed ETHOS behaviour: `ethos
--no-such-flag` exits 2 with 208 bytes on standard error and nothing on standard output; `ethos
--help` exits 0 with 1,866 bytes on standard output; `ethos --version` exits 0 printing
`ethos 0.2.0-beta.17 (...)` on standard output. The usage error wrote a reason and a next step,
not a usage synopsis. Installed Cyclopts defaults to `sys.exit(2)` on a parse error, the same
status argparse uses for a usage error.

## Goals / Non-Goals

**Goals:**

- One contract section states the observable CLI surface rules.
- One guidance paragraph names the per-language reference implementations as recommendations.

**Non-Goals:**

- A paradigm obligation, a gate or a repair command: help layout and exit status cannot be
  checked by a static pattern, and a check on library names would make recommendations mandatory.
- A bulk migration of existing argparse command lines.
- Naming libraries in the contract.

## Decisions

### The contract states the rules; the skill names the recommendations

`## CLI Surface` in the product design contract holds only what a person or a program can
observe, so a repository can be judged without knowing its library:

- `--help` and `-h` print help to standard output and exit 0. The help lists every option and
  argument that the declaration parsing the command accepts, and is generated from that
  declaration, not kept as a second text.
- A usage error — an unknown option or command, or a missing or invalid argument — writes the
  reason to standard error, with the usage or a next step that shows it, and exits 2. Without
  `--json`, standard output stays empty; with `--json`, it holds the refusal document of
  `Screen Surface` and nothing else. Any other failure exits non-zero; 0 means success.
- Each command-line program the repository installs (a console script, a built binary or a
  package `bin`) answers `--version` by printing one line to standard output that begins with
  the command's name and the version of the package that installs it, `<name> <version>`, and
  exits 0. The version comes from the single source that versions that package, not from a value
  kept beside it.
- `--json`, colour, `NO_COLOR` and diagnostics are those of `Screen Surface`; the section cites
  it and restates none of it.

Considered:

| Approach                                        | Enforceable by a static check | Makes a library mandatory | Reason                                                         |
| ----------------------------------------------- | ----------------------------- | ------------------------- | -------------------------------------------------------------- |
| Observable rules in the contract (chosen)       | no; held by tests and review  | no                        | A person reads them; each repository chooses its library.      |
| Library names in the contract                   | yes                           | yes                       | A repository on argparse would fail a rule it already follows. |
| A paradigm obligation with a regex on help text | no reliable pattern           | no                        | Help layout and exit status are behaviour, not source shape.   |

The per-language reference implementations are recommendations in the repository-work skill, the
place that already names the Screen Surface reference (aigw-cli `internal/terminal`):

- Python: Cyclopts for the command line; structlog on standard-library `logging`, with rich
  (`Console(stderr=True)`) for the human frame. Standard-library `logging` alone stays compliant.
- Go: cobra; `log/slog`; lipgloss.
- Rust: clap (derive); `tracing` with `tracing-subscriber`; owo-colors or comfy-table.
- Node/TypeScript: commander or clipanion; pino or consola; chalk or picocolors; `@clack/prompts`
  for interaction.

Each recommendation names the library; the repository configures it to meet the contract. Cobra
and commander exit 1 on an unknown flag by default, and Cobra's default version template prefixes
the version with `version`, so a Go or Node command sets the usage-error status to 2, the version
line to `<name> <version>`, and the positional arguments in the generated help. A new command line
or a substantially rewritten one follows the reference implementation; an existing argparse
command line migrates only when substantially changed. No bulk migration.

### The anchor joins the existing design-integrity check

`documents.design_owner.required_anchors` in `paradigm.toml` gains `cli-surface` after
`screen-surface`, and `tests/unit/contracts/test_repository_paradigm.py` names the new tuple.
The existing check `design_canonical_owner_anchor_missing` then keeps the section, as it does for
the other eight anchors. The anchor changes no repository verdict: it constrains the contract
document itself.

### Under the freeze

The Change adds a contract section and guidance and no check, so every repository's verdict and
reported gaps are the same before and after. It enters in the reporting state DR-0035 describes
and may land without a reporting cycle. Existing argparse command lines are not edited.

## Risks / Trade-offs

- A repository's test or review reads the old behaviour as compliant → the contract states the
  rules from the day it lands; the guidance names the reference implementations as
  recommendations, not as a migration order.
- A usage error that returns 1 stops being compliant → the contract states 2, the status
  Cyclopts, argparse and the installed ETHOS already return, and the skill says the reference
  library is configured to meet the contract.
- The installed ETHOS writes a reason and a next step on a usage error, not the usage synopsis →
  the contract accepts the usage or a next step that shows it.
- A command weighted as "installed program" is ambiguous → the section says the command-line
  programs the repository installs (console script, built binary or package `bin`), not helper
  scripts run from the tree.
