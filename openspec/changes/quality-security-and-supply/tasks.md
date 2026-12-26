# Tasks

## 1. Preconditions

- [ ] 1.1 Run the DR-0010/DR-0047/DR-0054/DR-0056 budget review, or cut scope, before implementation.
- [ ] 1.2 Confirm the Change lands after the `v0.3.0-beta.1` release window.

## 2. Implementation (after 1)

- [ ] 2.1 Base development role: add the ETHOS secret-scan, dependency-audit, vulnerability and Semgrep-baseline adapters.
- [ ] 2.2 Contract-document role: write the security and supply baseline rule text and the per-language policy declaration.
- [ ] 2.3 Fleet: enable CodeQL on GitHub-hosted repositories, Semgrep CE baseline on GitLab or local-only repositories, and gitleaks and dependency audits across all 19 other governed repositories and ETHOS.
