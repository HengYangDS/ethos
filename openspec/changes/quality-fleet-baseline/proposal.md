# Proposal

## Why

G-20 (2026-12-25), C-12 (strong paradigm consistency across governed repositories) and
C-46 (common parts sink into ETHOS) require the whole fleet to move onto the ETHOS
adapters and default baseline. The fleet inventory
(`build/runtime/work/plan-team-20261224/notes/fleet-checks-inventory-20261225.md`) shows
the per-language baseline missing or thin in many repositories: memory-ops has no
`.config/checks`, agent-rules, architecture-publications, openai-responses-proxy-rust and
symphron have few gates, and repository-private scripts run tools that ETHOS should own
(openai-responses-proxy `tools/quality/governance.py`, aigw-cli `tools/ci/size.go`,
architecture-publisher's knip script). ETHOS's own `.config/checks/<tool>/` directories hold
only native configuration and stay; it has no wrapper script to retire.

## What Changes

This Change is the fleet migration and retirement part of the C-46 architecture; draft
only. The 20-repository coverage matrix, migration order and retirement list are in
`quality-dead-code-and-size/design.md`.

- Each governed repository migrates to the ETHOS adapters: `.config/checks/<tool>/`
  declares only language, policy and thresholds; the profile names the baseline gates
  `required`; the ETHOS gate enforces them in the proof.
- Repository-private implementations retire in the same batch that switches the profile
  gate to the adapter (C-11); no dual track.
- C6 one by-language baseline set in the paradigm; a repository may add gates but not
  remove a baseline gate; a waiver is a dated declaration.
- C5 import-linter allowlist entries carry expiry dates.
- C7 pytest marker names and the 23 skip/xfail: the proof command has no `-m` filter
  (measured 2026-12-25), so the proof already runs every marker; decide whether
  `integration`/`slow`/`benchmark` stay as local-run names.
- Migration order across the quality Changes: budget review → A group zero-cost
  (`quality-gate-tightening`) → `quality-dead-code-and-size` (ETHOS adapter first) →
  this Change per repository → `quality-security-and-supply` → B group thresholds.
- Dead-code and scc gates are carried by `quality-dead-code-and-size`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-paradigm` (by-language baseline set and migration order). `skip_specs: true`.

## Impact

Each governed repository's `.config/checks`, profile gate declarations, `mise` lock and
retired scripts; owned by 纳管回流 and each repository's session. Precondition: each
repository's active worktree yields its lane before migration; ETHOS adapters accepted
first (`quality-dead-code-and-size`).
