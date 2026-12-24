# Design

## Context

Owner instruction G-20 (2026-12-25), C-12 (strong paradigm consistency across governed
repositories), C-46 (common things sink into ETHOS). Sources: fleet inventory
(`build/runtime/work/plan-team-20261224/notes/fleet-checks-inventory-20261225.md`),
one-pager (`.../quality-tightening-onepager-20261225.md`). Status: proposal only.

## Current state (measured 2026-12-25)

- `memory-ops` has no `.config/checks`; `agent-rules`, `architecture-publications`,
  `openai-responses-proxy-rust` and `symphron` have few gates; the per-language baseline is
  missing in many repositories (coverage in 8 of 19, gitleaks in 3, deptry in 4, pip-audit in
  2).
- The Rust repository has only the four rust-* profile gates and no cargo-audit/deny/machete
  (see `quality-gate-tightening` design).
- ETHOS's proof runs every pytest marker (no `-m` filter), so the 23 skip/xfail and the
  opt-in marker names are a naming question for local lanes, not a proof gap.
- Per-repository tool discovery counts are not measured yet; measuring them is a fleet-wide
  inventory item for the 纳管回流 session.

## Proposed items

- C6 one by-language baseline set in the paradigm; a repository may add gates but not remove
  a baseline gate; a waiver is a dated declaration.
- C5 import-linter allowlist entries carry expiry dates.
- C7 pytest marker names and the 23 skip/xfail: decide whether `integration`/`slow`/
  `benchmark` stay as local-run names.

## Decisions

- The baseline is declared once in the paradigm; the dead-code and scc gates live in
  `quality-dead-code-and-size` and are referenced here, not repeated.

## Risks

- Rolling out the baseline touches 19 repositories; each repository's session owns its own
  config and migration order.
