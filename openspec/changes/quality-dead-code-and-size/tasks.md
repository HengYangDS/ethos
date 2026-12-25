# Tasks

## 1. Preconditions

- [ ] 1.1 Run the DR-0010/DR-0047/DR-0054 budget review, or cut scope, before any implementation code.
- [ ] 1.2 Confirm the Change lands after the `v0.3.0-beta.1` release window.

## 2. Design acceptance

- [ ] 2.1 Coordinator puts the C-46 architecture and the 20-repository matrix to the owner; record the decision.

## 3. Implementation (after 1 and 2)

- [ ] 3.1 Add the ETHOS dead-code adapter (vulture, knip, golangci-lint `unused`, cargo-machete) into the `code_quality` static-analysis axis.
- [ ] 3.2 Add the ETHOS scc size gate beside `source-budget` with per-category thresholds.
- [ ] 3.3 Write the paradigm default set and default `required` declarations.
