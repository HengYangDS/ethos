# Tasks

## 1. Preconditions

- [ ] 1.1 Re-measure the ruff and ty readings at the current head (`86f6eeae4` or later); include `tests/unit` in the ty measurement first.
- [ ] 1.2 Run the DR-0010/DR-0047/DR-0054/DR-0056 budget review, or cut scope, before implementation.
- [ ] 1.3 Confirm the Change lands after the `v0.3.0-beta.1` release window.

## 2. Implementation (after 1)

- [ ] 2.1 Contract-document role: write the A9 strict-setting rule text (vulture 80, di-effect `ty all = "error"`, aigw-cli thresholds).
- [ ] 2.2 Base development role: staged removal of the ETHOS ruff and ty ignores, report first then refuse.
