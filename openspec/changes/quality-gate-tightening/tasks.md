# Tasks

## 1. Preconditions

- [x] 1.1 Run the DR-0010/DR-0047/DR-0054/DR-0056 budget review, or cut scope, before any
      product gate change (product 1,020 free lines, tests 393 free lines). DR-0058 at `dev`
      `d9f3e581e`: product 94,539 of 95,000 (461 free), tests 130,521 of 135,000 (4,479 free),
      tools 8,831 of 10,000; ceilings kept, product recheck point at 94,750.
- [ ] 1.2 Confirm the Change lands after the `v0.3.0-beta.1` release window.

## 2. Implementation (after 1)

- [x] 2.1 Contract-document role: write the A5 paradigm/reference text (external-links is
      hosted-only) and the A10 scc report rule text. Landed in `repository-paradigm` by
      `quality-gate-rule-text`: requirements "External link checking stays hosted" and "The scc
      gate reports complexity and has one owner".
- [ ] 2.2 Base development role: A2 `local-install-smoke` policy to `required`, A3 `schemas`
      into a proof set or removed, A4 `mutmut` into proof, A6 `repository-hygiene` into the
      default proof set, A7 efficacy ledger entries, A8 pre-commit `ty` and `secrets`.
