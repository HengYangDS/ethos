# Proposal

## Why

G-20 (2026-12-25) asks for stricter lint and type checks; C-45 asks to use mature tools
fully. The audit (`quality-gate-audit-20261225.md`) found ETHOS's ruff ignores D101–D107,
S603, S607, a large tests ignore and max-bool-expr 23, and ty ignores four diagnostics and
excludes `tests/unit`. Measured on 2026-12-25 (lane worktree at dev `03961ef13`):

- ruff with the global ignores removed (`ignore = []`, `/tmp/ruff-noignore.toml`):
  1,782 errors — D103 1,475, S603 123, D102 73, S607 59, D101 30, D107 21, D105 1.
- ty with the four ignores set to `error` (`/tmp/ty-noignore.toml`): 368 diagnostics —
  truthiness-test-of-none-union 179, unsound-return 170, unsound-assignment 16,
  unsound-yield 3.

Removing the ignores wholesale is a large change, so this is priority (2) and staged.
Other repositories' strict settings (A9) belong to the same standard.

## What Changes

Priority (2) of the follow-up list in `quality-dead-code-and-size`; draft only.

- Contract-document role: rule text for strict settings of installed tools (A9):
  openai-responses-proxy vulture 100 to 80 (carried in `quality-dead-code-and-size`),
  di-effect `ty all = "error"`, aigw-cli golangci-lint thresholds (cyclop 25 to 15,
  gocognit 45 to 20, funlen 120/60 to 80/50, evaluate gocritic defaults).
- Base development role: staged removal of ETHOS ruff and ty ignores, measured by the
  counts above; each ignore group is a staged target, report first then refuse.
- C-46: strictness is a paradigm default; repositories declare overrides in
  `.config/checks/<tool>/`, never a private runner.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-paradigm` and `quality`. `skip_specs: true`.

## Impact

ETHOS `.config/checks/ruff` and `.config/checks/ty`; di-effect and aigw-cli gate configs.
Precondition: budget review before implementation; lands after `v0.3.0-beta.1`.
