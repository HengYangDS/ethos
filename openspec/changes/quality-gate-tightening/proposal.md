# Proposal

## Why

G-20 (2026-12-25) asks to tighten the quality system; the verification audit
(`build/runtime/work/plan-team-20261224/notes/quality-gate-audit-20261225.md`) found
gates that exist but are advisory, unarmed or unmeasured. C-46 adds that common parts
sink into ETHOS and each repository declares only policy. This Change is priority (1) of
the follow-up list: zero-cost activation of gates ETHOS already has, before new tools.

## What Changes

Contract-document role:

- A5 paradigm/reference text: full proof excludes `external-links`; it is hosted-only.
- A10 rule text: scc complexity output is a report item (the scc gate itself is in
  `quality-dead-code-and-size`).

Base development role (product gate wiring):

- A2 `local-install-smoke` policy `None` to `required`.
- A3 `schemas` into a proof set, or remove the registered gate.
- A4 `mutmut` into proof as an independent gate, single file first.
- A6 `repository-hygiene` into the default proof set.
- A7 gate efficacy ledger: add `secrets`, `dependency-vulnerabilities`,
  `repository-hygiene`, `python-types` to `CREDITED` with marked tests.
- A8 pre-commit: add `ty` and `secrets`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-paradigm`: the A5 external-links hosted-only text and the A10 scc complexity report
rule landed through the Change `quality-gate-rule-text`, which carries that delta. The product
wiring of the `quality` proof set and gate declarations changes no requirement, so this Change
keeps `skip_specs: true`.

## Impact

`.ethos/profile.toml` proof set, gate code and pre-commit config, paradigm text.
Precondition: A2–A8 change product gate code and tests and will meet the product 1,020
free and tests 393 free lines; implementation needs the DR-0010/DR-0047/DR-0054/DR-0056
budget review or a scope cut first, and lands after the `v0.3.0-beta.1` window. A10 is
rule text only; the scc gate has one owner in `quality-dead-code-and-size`.
