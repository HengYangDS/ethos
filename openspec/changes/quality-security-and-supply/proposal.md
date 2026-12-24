# Proposal

## Why

The owner asked on 2026-12-25 (G-20) to bring other quality tools into the unified quality
gates. The survey and audit (notes `quality-tool-inventory-20261225.md`,
`quality-gate-audit-20261225.md`) found security and supply checks in only a few repositories:
gitleaks in 3 repositories, deptry in 4, pip-audit in 2, no CodeQL or Semgrep, and a
vulnerability policy that reports discoverable items with no official fix without blocking.

## What Changes

Proposal only; not implemented:

- C3 security scanning: GitHub-hosted repositories enable CodeQL default setup (zero
  maintenance); repositories with GitLab or local-only remotes add Semgrep CE with a baseline
  that reports only new findings; gitleaks extended to every repository.
- C4 dependency and supply: dependency audit (deptry for Python, pip-audit or uv audit)
  across every repository with the language; fixable vulnerabilities block, unfixable ones
  carry a dated review; review the four deptry ignores and lychee's accepted 503.
- Semgrep baseline and gitleaks report before refusing.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-paradigm` (security and supply baseline). `skip_specs: true`.

## Impact

Per-repository `.config/checks` and CI workflows; ETHOS's packaged gate declarations if the
baseline is enforced by a gate; fleet rollout by each repository's session.
