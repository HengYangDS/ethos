# Proposal

## Why

The owner asked on 2026-12-25 whether governed repositories still run scc, dead-code
removal and other quality tools, set the goal (G-20): unify, complete and tighten the whole
quality assurance system across the governed repositories and ETHOS, and added (C-46):
follow ETHOS's position as the unified base, extract common parts down into ETHOS for
systemic, institutional guarantees.

A read-only survey of the 19 governed repositories and ETHOS (evidence:
`build/runtime/work/plan-team-20261224/notes/quality-tool-inventory-20261225.md`) found:

- A dead-code check exists in three repositories, with three different tools:
  architecture-publisher runs knip 6.53.0; openai-responses-proxy runs vulture 2.16;
  aigw-cli enables golangci-lint 2.16.0 `unused`. The other sixteen governed repositories
  and ETHOS have none. Ruff `F` rules and ESLint catch unused imports and locals within a
  file, not dead modules or exports across files.
- scc is a gate only in aigw-cli, where `.config/checks/scc/policy.toml` holds per-file
  budgets of 500 code lines and 500 specification lines, run by `tools/ci/size.go`. ETHOS
  uses scc only as the source-budget cross-check (`tools/ci/hosted_verification.py:99`,
  version 4.1.0). The other 18 governed repositories have none.
- ETHOS has 23 `.config/checks` gates and the `code_quality` static-analysis and behaviour
  reports for Python, Go, JavaScript and scripts; none analyses dead code.
- Each repository that runs one of these tools calls it through its own script or config
  (openai-responses-proxy `tools/quality/governance.py`, aigw-cli `tools/ci/size.go`,
  architecture-publisher's knip script, ETHOS's own `.config/checks/<tool>/` directories):
  parallel implementations of the same capability, contrary to C-46.

Research first (C-44), from the tools' own documentation:

- vulture (Python) finds unused functions, methods, classes, arguments, imports, attributes
  and unreachable code with confidence levels (100 for arguments and unreachable code, 60
  for functions and attributes) and exits 3 when it finds dead code. Best practice: raise
  `--min-confidence`, prefer a generated whitelist for false positives over `noqa`, and
  re-run after deletions. The 60 band has false positives on `getattr`, decorators and
  plugins and needs a whitelist.
- knip (JavaScript/TypeScript) reports unused files, dependencies and exports. Its CI
  guidance runs the default mode and `--production` (and `--strict`, which implies
  production and adds per-workspace peer and unlisted dependency checks) separately
  against one shared config. It depends on entry declarations; repositories without a knip
  config (ddwg-film, ethos-film, filmkit) and dynamic entry points produce false positives
  on the first run.
- golangci-lint `unused` (Go) checks unused constants, variables, functions and types, but
  only unexported symbols; exported dead code is not reported. `deadcode` reports only
  unused functions; the project's discussion rates `unused` the more accurate choice.
- Rust: cargo-machete matches crate names textually (fast, no build, moderately
  imprecise); cargo-udeps needs a nightly toolchain; cargo-shear is newer; Cargo 1.100
  itself is adding an unused-dependency lint. No Rust dead-code tool is declared in
  openai-responses-proxy-rust today.
- scc counts code lines, complexity and per-file size (`--by-file`, `-s complexity`); its
  complexity score is an approximation comparable only within a language.

## What Changes

Direction under G-20 and C-46, for review before implementation. Scope of this Change is
limited to dead code, scc size and complexity, the paradigm standard and its default
`required` state; the other tightenings are separate Changes listed under Impact.

- **ETHOS provides the gate capability (C-46).** ETHOS owns one packaged gate adapter per
  capability and language: dead code (vulture for Python, knip for JavaScript/TypeScript,
  golangci-lint `unused` for Go, cargo-machete for Rust) and size/complexity (scc), beside
  the existing coverage, types, secrets, supply and import-boundary adapters. Each governed
  repository's `.config/checks/<tool>/` declares only language, policy and thresholds; it
  writes no tool-invocation script. The adapter passes the repository policy to the
  tool-locked version and reports into the proof's static-analysis axis (dead code) and a
  size gate beside `source-budget` (scc). The full design is in `design.md`.
- **Paradigm default set.** The paradigm names, per language, the required dead-code and
  scc checks; they are on by default and `required` in the proof for every governed
  repository holding the language, ETHOS included. A repository may add gates and stricter
  thresholds, never remove a baseline gate; a waiver is a dated declaration.
- **scc thresholds by category.** Per-file code-size and complexity budgets set by
  category (product code, documentation, accepted specs, generated pages) rather than one
  uniform number, with immutable records such as `openspec/changes/archive/` excluded.
  Cross-language complexity is reported first and not blocked.
- **Deduplication and single owner.** The new dead-code gate only covers cross-file and
  cross-module dead code; in-file unused imports and locals stay with ruff, ESLint and
  golangci-lint. `code_quality` static report, `source-budget` and the format-selection scc
  cross-check each keep their single owner. Repository-private scripts that call these
  tools retire when the ETHOS adapter takes over (C-11); no dual track.
- **Tightening order.** Each repository reports first, then refuses, when the new gate is
  armed there; a threshold already in a repository and stricter than the standard is kept.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-paradigm` (the quality tool standard and default set) and `quality` (the
static-analysis and size gates, and their evidence in the proof). `skip_specs: true` while
this is a draft.

## Impact

- Base development role: ETHOS packaged gate adapters and the `code_quality` adapter.
- Contract-document role: paradigm standard text and default gate declarations.
- 纳管回流 and each repository's session: migration of all 19 governed repositories and
  retirement of their private implementations (matrix in `design.md`; carried by
  `quality-fleet-baseline`).
- Precondition: this Change changes documents only and uses no budget; the implementation
  (adapter code and tests) must first pass a DR-0010/DR-0047/DR-0054 budget review or cut
  scope, because product and test budgets are already past the recheck line.
- Follow-up Changes, in priority order: (1) zero-cost activation of existing gates
  (`quality-zero-cost-activation`); (2) type and lint strictness
  (`quality-type-lint-strictness`); (3) coverage and mutation
  (`quality-coverage-and-mutation`); (4) advisory rules to required
  (`quality-advisory-to-required`); (5) security and supply unification
  (`quality-security-and-supply`).
