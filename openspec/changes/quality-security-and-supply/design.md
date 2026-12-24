# Design

## Context

Owner instruction G-20 (2026-12-25) and C-44 (research best practice first), C-45 (use mature
tools fully). Sources: the fleet inventory
(`build/runtime/work/plan-team-20261224/notes/fleet-checks-inventory-20261225.md`) and the
verification audit (`.../quality-gate-audit-20261225.md`). Status: proposal only.

## Current state

- gitleaks is configured in 3 repositories (di-effect, dmgr and one more); deptry in 4;
  pip-audit in 2; no CodeQL or Semgrep configuration in any of the 19 governed repositories
  or ETHOS.
- ETHOS's vulnerability policy reports items with no official fix without blocking.

## Proposed items

- C3 security scanning: GitHub-hosted repositories enable CodeQL default setup; repositories
  with GitLab or local-only remotes add Semgrep CE with a baseline that reports new findings
  only; gitleaks extends to every repository. Source: GitHub CodeQL default setup docs;
  Semgrep baseline docs (see the one-pager's research list).
- C4 dependency and supply: deptry (Python) or the language's native audit across every
  repository that has the language; fixable vulnerabilities block; unfixable ones carry a
  dated review. Review the four deptry ignores and lychee's accepted 503.

## Decisions

- CodeQL on GitHub needs no local wiring; Semgrep covers the GitLab and local-only case.
- Semgrep baseline and gitleaks start as report, then refuse.

## Risks

- Semgrep CE adds a tool to install and lock in each repository; the baseline hides older
  findings and needs a review date.
