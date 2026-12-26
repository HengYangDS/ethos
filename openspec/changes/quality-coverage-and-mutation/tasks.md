# Tasks

## 1. Preconditions

- [ ] 1.1 Measure ETHOS's current branch coverage (fresh full pytest with coverage, heavy work through host admission); set the threshold to `max(measured, 95)`.
- [ ] 1.2 Run the DR-0010/DR-0047/DR-0054/DR-0056 budget review, or cut scope, before implementation.
- [ ] 1.3 Confirm the Change lands after the `v0.3.0-beta.1` release window.

## 2. Implementation (after 1)

- [ ] 2.1 Base development role: set the coverage threshold from the measurement (never below 95) and expand mutmut into the proof with an explicit break threshold; Stryker adopters declare a non-null break score.
