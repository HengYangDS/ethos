# Proposal

## Why

G-20 (2026-12-25) and C-45 ask for security and supply checks unified across the fleet;
C-46 asks that common parts sink into ETHOS. The survey and audit
(`quality-tool-inventory-20261225.md`, `quality-gate-audit-20261225.md`) found security
and supply checks in only a few repositories: gitleaks in 3, deptry in 4, pip-audit in 2,
no CodeQL or Semgrep in any of the 20 governed repositories or ETHOS, and a vulnerability
policy that reports discoverable items with no official fix without blocking. memory-ops
has no `.config/checks` at all.

## What Changes

Priority (5) of the follow-up list in `quality-dead-code-and-size`; draft only.

- C-46: security and supply become ETHOS gate adapters (secret scan, dependency audit,
  vulnerability audit, supply scan, Semgrep baseline runner); repositories declare only
  language, policy and thresholds in `.config/checks/<tool>/` and write no tool-invocation
  script; the proof enforces the baseline through the ETHOS adapters. Per-repository
  table is in `design.md`.
- C3 security scanning: GitHub-hosted repositories enable CodeQL default setup (zero
  maintenance); repositories with GitLab or local-only remotes add Semgrep CE with a
  baseline that reports new findings only; gitleaks extends to every repository.
- C4 dependency and supply: dependency audit (deptry for Python, pip-audit or uv audit)
  across every repository that has the language; fixable vulnerabilities block, unfixable
  ones carry a dated review; review the four deptry ignores and lychee's accepted 503.
- Fleet coverage: all 20 governed repositories plus ETHOS; memory-ops builds
  `.config/checks` from zero as part of the migration (`quality-fleet-baseline`).
- Report before refuse: Semgrep baseline and gitleaks start as report, then refuse.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-paradigm` and `quality` (security and supply baseline). `skip_specs: true`.

## Impact

Per-repository `.config/checks` and CI workflows; ETHOS packaged gate adapters. Precondition:
DR-0010/DR-0047/DR-0054/DR-0056 budget review before implementation; lands after `v0.3.0-beta.1`; fleet rollout by each
repository's session.
