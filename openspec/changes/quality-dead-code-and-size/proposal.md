# Proposal

## Why

The owner asked on 2026-12-25 whether governed repositories still run scc, dead-code
removal and other quality tools, and then set the goal (G-20): unify, complete and tighten
the whole quality assurance system across the governed repositories and ETHOS, with scc,
dead-code checks and other quality tools brought into unified quality gates, gaps filled,
and gates and thresholds made stricter (advisory to required, on by default).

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
  version 4.1.0). The other seventeen repositories have none.
- ETHOS has 23 `.config/checks` gates and the `code_quality` static-analysis and behaviour
  reports for Python, Go, JavaScript and scripts; none analyses dead code.

Research first (C-44), from the tools' own documentation:

- vulture (Python) finds unused functions, methods, classes, arguments, imports, attributes
  and unreachable code with confidence levels (100 for arguments and unreachable code, 60
  for functions and attributes) and exits 3 when it finds dead code. Best practice: raise
  `--min-confidence`, prefer a generated whitelist for false positives over `noqa`, and
  re-run after deletions.
- knip (JavaScript/TypeScript) reports unused files, dependencies and exports. Its CI
  guidance runs the default mode and `--production` (and `--strict`, which implies
  production and adds per-workspace peer and unlisted dependency checks) separately
  against one shared config.
- golangci-lint `unused` (Go) checks unused constants, variables, functions and types, but
  only unexported symbols; `deadcode` reports only unused functions; the project's
  discussion rates `unused` the more accurate choice.
- Rust: cargo-machete matches crate names textually (fast, no build, moderately
  imprecise); cargo-udeps needs a nightly toolchain; cargo-shear is newer; Cargo 1.100
  itself is adding an unused-dependency lint. No Rust dead-code tool is declared in
  openai-responses-proxy-rust today.
- scc counts code lines, complexity and per-file size (`--by-file`, `-s complexity`); its
  complexity score is an approximation comparable only within a language.

## What Changes

Direction under G-20, for review before implementation:

- **One standard in ETHOS.** The paradigm names, for each language, a required dead-code
  check and a required scc-based code-size and complexity check, on by default and
  `required` in the proof for every governed repository that holds the language, including
  ETHOS itself.
- **Layering.** ETHOS owns the obligation and the packaged gate declaration (the
  `code_quality` static-analysis axis for dead code, a scc size gate beside `source-budget`
  for size); each repository's `.config/checks/<tool>/` owns the tool policy and its
  `mise` lock owns the version, as `docs/governance/adoption-contract.md:33` assigns
  tool-named native inputs. The adapter passes the repository-declared policy to the
  locked tool, so the result counts in the proof's static-analysis axis rather than a
  repository-private script.
- **Tools per language.** Python vulture (`min_confidence = 100`, whitelist policy);
  JavaScript/TypeScript knip (default and `--production --strict` runs); Go golangci-lint
  `unused` (with `deadcode` as a complement if the review asks); Rust cargo-machete where
  the crate is present, cargo-udeps only if a nightly toolchain is accepted. Tools and
  versions come from each repository's lock; nothing is built.
- **scc.** A uniform gate for per-file code-size and complexity budgets, following
  aigw-cli's 500/500 policy shape; ETHOS's source-budget remains the aggregate
  line-equivalent ceiling, and its scc use as cross-check stays.
- **Tightening order.** Each repository reports first, then refuses, when the new gate is
  armed there; a threshold already in a repository and stricter than the standard is kept.
  The standard's thresholds are set in the design from the measured fleet readings.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-paradigm` (the quality tool standard) and `quality` (the static-analysis and
size gates, and their evidence in the proof). `skip_specs: true` while this is a draft.

## Impact

ETHOS packaged gates and the `code_quality` adapter (product code, base research role);
each governed repository's `.config/checks`, profile gate declarations and `mise` lock. The
fleet rollout stays with each repository's session. No tool is built.
