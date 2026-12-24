# Proposal

## Why

The owner asked on 2026-12-25 (G-20) for one declaration across ETHOS and the governed
repositories (C-12). The fleet inventory (`fleet-checks-inventory-20261225.md`) found the
per-language baseline missing or thin in many repositories: memory-ops has no `.config/checks`,
agent-rules, architecture-publications, openai-responses-proxy-rust and symphron have few
gates, and coverage/eight other checks exist only in some.

## What Changes

Proposal only; not implemented:

- C6 by-language baseline set, declared once in the paradigm; each repository may add gates
  but not remove a baseline gate, and a waiver is a dated declaration. Baseline sketch:
  Python (ruff, ty, pytest, coverage, deptry or pip-audit, gitleaks, vulture, import-linter,
  scc size), JavaScript/TypeScript (eslint and tsc in strict mode, knip, c8, prettier,
  markdownlint, secret scan, scc), Go (golangci-lint full linter set with tightened
  thresholds, gosec, govulncheck, scc), Rust (rustfmt, clippy, cargo-audit or deny,
  cargo-machete, scc), documentation-only repositories (prettier, markdownlint-cli2, vale,
  lychee, gitleaks).
- C5 import-linter allowlist entries get expiry dates; C7 pytest opt-in markers and the
  23 skipped tests: the proof command has no `-m` filter (measured 2026-12-25), so the
  proof already runs every marker; decide whether the marker names still mean opt-in for
  local lanes.
- Dead-code and scc gates are carried by `quality-dead-code-and-size`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-paradigm` (by-language baseline set). `skip_specs: true`.

## Impact

Paradigm text and each governed repository's `.config/checks`, profile gate declarations
and tool locks. Product gate adapters if the baseline is enforced by one (base development
role). Fleet rollout stays with each repository's session.
