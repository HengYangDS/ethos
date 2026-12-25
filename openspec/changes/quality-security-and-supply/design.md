# Design

## Context

Owner G-20, C-44, C-45 and C-46 (2026-12-25). Sources: fleet inventory
(`build/runtime/work/plan-team-20261224/notes/fleet-checks-inventory-20261225.md`) and
verification audit (`.../quality-gate-audit-20261225.md`). Priority (5), draft only.

## Goals / Non-Goals

Goals: security and supply adapters in ETHOS, CodeQL/Semgrep/gitleaks and dependency
audits across all 20 governed repositories and ETHOS. Non-goals: fixing every finding in
this Change.

## Current state

- gitleaks in 3 repositories, deptry in 4, pip-audit in 2; no CodeQL or Semgrep
  configuration in any of the 20 governed repositories or ETHOS.
- ETHOS's vulnerability policy reports items with no official fix without blocking.
- memory-ops has no `.config/checks`.

## Architecture (C-46)

ETHOS provides the gate capability; a repository only declares policy. Concretely:

- ETHOS gate adapters: secret scan (gitleaks), dependency audit (deptry for Python,
  pip-audit or uv audit for Python, the language's native audit otherwise), vulnerability
  audit (pip-audit), supply scan, and the Semgrep CE baseline runner. Each adapter owns
  the tool's command line, config shape, output format and exit codes, and runs the tool
  at the version locked in the repository's `mise` lock.
- A repository declares only language, policy and thresholds in
  `.config/checks/<tool>/<tool>.toml`: ignore lists, dated reviews, and the Semgrep
  baseline file. It writes no tool-invocation script and no Semgrep or gitleaks wrapper.
- The paradigm declares the security and supply baseline once; the profile names the
  baseline gates `required`. ETHOS enforces them through its own gate adapters in the
  proof, not through a condition on repository config.
- CodeQL is the one GitHub-hosted service: enabled in the repository's GitHub settings
  (default setup), not a local adapter.
- Repository-private scripts and configs that call these tools retire in the same batch
  that switches the profile gate to the adapter (C-11); no dual track.

## Proposed items

- C3: CodeQL default setup on GitHub-hosted repositories; Semgrep CE with a baseline on
  GitLab or local-only repositories; gitleaks everywhere. The Semgrep baseline is an
  ETHOS adapter input declared in `.config/checks/semgrep/`, not a repository script.
- C4: dependency audit per language; fixable vulnerabilities block; unfixable ones carry
  a dated review; review the four deptry ignores and lychee's accepted 503.

## Per-repository coverage (20 governed repositories + ETHOS)

| Repository                      | Language     | Current security/supply                       | Target baseline                                                            | Note            |
| ------------------------------- | ------------ | --------------------------------------------- | -------------------------------------------------------------------------- | --------------- |
| agent-rules                     | Markdown     | none                                          | gitleaks; CodeQL n/a                                                       | thin repo       |
| agentic-workstation-notes       | Python + JS  | none                                          | gitleaks; pip-audit; CodeQL                                                | —               |
| aigw-cli                        | Go           | secrets check; dependencies                   | gitleaks; govulncheck via ETHOS adapter; CodeQL                            | —               |
| architecture-publications       | Markdown     | none                                          | gitleaks; CodeQL n/a                                                       | thin repo       |
| architecture-publisher          | TypeScript   | none                                          | gitleaks; npm audit via ETHOS adapter; CodeQL                              | —               |
| data-department-recruitment     | Python       | none                                          | gitleaks; pip-audit; CodeQL                                                | —               |
| data-department-work-guidelines | Markdown     | none                                          | gitleaks; CodeQL n/a                                                       | thin repo       |
| ddwg-film                       | Python + JS  | none                                          | gitleaks; pip-audit; CodeQL                                                | —               |
| di-effect                       | Python       | gitleaks, deptry, pip-audit                   | keep; ETHOS adapter takes over                                             | —               |
| dmgr                            | Python + SQL | gitleaks, deptry, pip-audit                   | keep; ETHOS adapter takes over                                             | —               |
| ethos-film                      | Python + JS  | none                                          | gitleaks; pip-audit; CodeQL                                                | —               |
| filmkit                         | Python + JS  | deptry                                        | gitleaks; pip-audit; CodeQL                                                | —               |
| local-models                    | Python       | none                                          | gitleaks; pip-audit; CodeQL                                                | —               |
| memory-ops                      | Python       | none; no `.config/checks`                     | build `.config/checks` from zero: gitleaks, pip-audit; CodeQL              | from zero       |
| openai-responses-proxy          | Python       | gitleaks, deptry, pip-audit, supply           | keep; ETHOS adapter takes over                                             | —               |
| openai-responses-proxy-rust     | Rust         | none                                          | Rust fill: gitleaks; cargo-audit (or cargo-deny) via ETHOS adapter; CodeQL | Rust supply gap |
| rethinking-work                 | Python       | none                                          | gitleaks; pip-audit; CodeQL                                                | —               |
| symphron                        | Python       | none                                          | gitleaks; pip-audit; CodeQL                                                | thin repo       |
| toolchain-management            | Python       | none                                          | gitleaks; pip-audit; CodeQL                                                | —               |
| web-ingestion-benchmark         | Python       | none                                          | gitleaks; pip-audit; CodeQL                                                | thin repo       |
| ETHOS                           | Python       | secrets gate; vulnerability gate reports only | ETHOS adapters; vulnerability policy fixable blocks                        | —               |

## Decisions

- CodeQL on GitHub, Semgrep CE baseline on GitLab/local-only; gitleaks everywhere.
- Report first, then refuse.

## Preconditions

- Budget: DR-0010/DR-0047/DR-0054/DR-0056 review before implementation.
- Release window: after `v0.3.0-beta.1`.

## Risks / Trade-offs

- The Semgrep CE binary is installed and locked through the repository's `mise` lock by
  the ETHOS adapter, not by a repository script; the baseline hides older findings and
  needs a review date.
