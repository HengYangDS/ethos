# Tasks

## 1. Absorbed-ref retirement accepts an expired Lease row

- [x] 1.1 Admit a missing or expired Lease row in the absorbed-ref preview, and refuse valid and
      unknown rows with the existing state gap.
- [x] 1.2 Re-observe the row at effect time, revoke the exact expired row after the ref deletion,
      and block with `absorbed_ref_lease_drift` on any other state.
- [x] 1.3 Cover both cases with regressions in `tests/unit/lanes/retirement/`.

## 2. Revoke an expired Lease row whose ref is absent

- [x] 2.1 Add `ethos lane lease revoke` with the four Lease coordinates, its gaps and its apply
      through `revoke_lease`.
- [x] 2.2 Add the spec delta and regenerate `docs/reference/commands.md`.
- [x] 2.3 Cover preview, apply, stale coordinates, an existing ref and a non-accepted root.

## 3. Record and residual rows

- [x] 3.1 Record the Change under `[Unreleased]` in `CHANGELOG.md`.

## Workflow follow-up

- After this Change lands, retire the ETHOS branch `work/20261204-test-budget-step-120` through
  the updated `absorbed-ref` path.
- After this Change lands, clear the five leftover expired Lease rows: four in aigw-cli and one in
  openai-responses-proxy, one `ethos lane lease revoke --apply` per row on each accepted root.
- Review, archive, prove, publish, land and retire with the lane that carries this Change.
