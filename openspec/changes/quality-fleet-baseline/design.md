# Design

## Context

Owner G-20, C-12 and C-46 (2026-12-25). Sources: fleet inventory
(`build/runtime/work/plan-team-20261224/notes/fleet-checks-inventory-20261225.md`),
one-pager (`.../quality-tightening-onepager-20261225.md`), and the 20-repository matrix in
`quality-dead-code-and-size/design.md`. Draft only.

## Goals / Non-Goals

Goals: migrate all 20 governed repositories to ETHOS adapters, retire private scripts, declare
the by-language baseline. Non-goals: building adapters (quality-dead-code-and-size) or fixing
findings.

## Current state (measured 2026-12-25)

- memory-ops has no `.config/checks`; agent-rules, architecture-publications,
  openai-responses-proxy-rust, symphron and web-ingestion-benchmark have few gates;
  coverage in 9 of 20, gitleaks in 3, deptry in 4, pip-audit in 2.
- 11 repositories have active worktrees; each must yield before migration.
- Per-repository tool discovery counts are not measured yet; measuring them is a fleet
  inventory item for the 纳管回流 session.

## Enforcement (C-46)

ETHOS gate adapters provide each capability; the proof enforces the paradigm's
by-language baseline through those adapters. A repository declares only language, policy
and thresholds in `.config/checks/<tool>/` and names the baseline gates `required` in its
profile. No repository-private runner is part of the baseline.

## Migration order

Across the quality Changes: budget review (DR-0010/DR-0047/DR-0054/DR-0056) → A group
zero-cost (`quality-gate-tightening`) → `quality-dead-code-and-size` (ETHOS adapter
first) → this Change per repository → `quality-security-and-supply` → B group thresholds
(`quality-type-lint-strictness`, `quality-coverage-and-mutation`).

1. ETHOS itself: build and prove the adapters. Its `.config/checks/<tool>/` directories hold
   only native configuration and stay (confirmed 2026-12-27); no wrapper script retires.
2. Repositories that already run the tool: openai-responses-proxy (vulture, gitleaks,
   deptry), aigw-cli (scc, golangci-lint), architecture-publisher (knip) — retire their
   private scripts in the same batch.
3. Repositories with a ruff/ESLint base but no dead-code gate: di-effect, dmgr, ddwg-film,
   `ethos-film`, filmkit, local-models, rethinking-work, symphron, toolchain-management,
   web-ingestion-benchmark, data-department-recruitment.

   (agentic-workstation-notes joins this group with a c8, coverage, ESLint, pre-commit,
   prettier and pytest check set and no dead-code or scc gate.)

4. Thin repositories and memory-ops from zero: agent-rules, architecture-publications,
   data-department-work-guidelines, web-ingestion-benchmark, openai-responses-proxy-rust,
   memory-ops.

## Decisions

- The baseline is declared once in the paradigm; the dead-code and scc gates live in
  `quality-dead-code-and-size` and are referenced here, not repeated.
- No repository-private runner stays after the adapter lands.

## Preconditions

- Each repository's active lane yields; adapters accepted first.
- Budget: DR-0010/DR-0047/DR-0054 review before implementation; after
  `v0.3.0-beta.1`.

## Risks / Trade-offs

- The 20-repository matrix (language, type, current gates, gap, target baseline,
  migration order, retirement, prerequisite) lives in `quality-dead-code-and-size/design.md`.
- Rolling out touches 20 repositories; each repository's session owns its config and
  order.
- A thin repository's first full baseline may surface many findings; report first, then
  refuse.
