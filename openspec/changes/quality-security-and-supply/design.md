# Design

## Context

Owner G-20, C-44, C-45 and C-46 (2026-12-25). Sources: fleet inventory
(`build/runtime/work/plan-team-20261224/notes/fleet-checks-inventory-20261225.md`) and
verification audit (`.../quality-gate-audit-20261225.md`). Priority (5), draft only.

## Goals / Non-Goals

Goals: security and supply adapters in ETHOS, CodeQL/Semgrep/gitleaks and dependency audits across all 18 governed repositories and ETHOS. Non-goals: fixing every finding in this Change.

## Current state

- gitleaks in 3 repositories, deptry in 4, pip-audit in 2; no CodeQL or Semgrep
  configuration in any of the 19 governed repositories or ETHOS.
- ETHOS's vulnerability policy reports items with no official fix without blocking.
- memory-ops has no `.config/checks`.

## Architecture (C-46)

ETHOS provides the secret-scan, dependency-audit and vulnerability adapters; a repository
declares policy only (ignore lists, dated reviews) in `.config/checks/<tool>/`; the proof
set declares the baseline required. Repository-private runners retire with the adapter
(`quality-fleet-baseline`).

## Proposed items

- C3: CodeQL default setup on GitHub-hosted repositories; Semgrep CE with a baseline on
  GitLab or local-only repositories; gitleaks everywhere.
- C4: dependency audit per language; fixable vulnerabilities block; unfixable ones carry
  a dated review; review the four deptry ignores and lychee's accepted 503.

## Decisions

- CodeQL on GitHub, Semgrep CE baseline on GitLab/local-only; gitleaks everywhere.
- Report first, then refuse.

## Preconditions

- Budget: DR-0010/DR-0047/DR-0054 review before implementation.
- Release window: after `v0.3.0-beta.1`.

## Risks / Trade-offs

- Semgrep CE adds a tool to install and lock in each repository; the baseline hides older
  findings and needs a review date.
