# Design

## Context

Owner G-20 and C-45 (2026-12-25); audit `quality-gate-audit-20261225.md`; measurements of
2026-12-25 recorded in the proposal. Priority (2), draft only.

## Goals / Non-Goals

Goals: staged removal of ETHOS ruff and ty ignores, and strict settings for installed tools
(A9). Non-goals: adding new linters, coverage or mutation.

## Measured readings

These readings were taken at dev `03961ef13`; the current head is `86f6eeae4`. Re-measure
them at the current head (`86f6eeae4` or later) before implementation. ty's current
`include` excludes `tests/unit`; first bring `tests/unit` into the ty measurement and
staging, then measure and set the staging targets.

- ruff without global ignores: 1,782 (D103 1,475; S603 123; D102 73; S607 59; D101 30;
  D107 21; D105 1). Docstring rules (D101–D107) are the bulk; the S603/S607 subprocess
  warnings come next.
- ty with four ignores restored: 368 (truthiness-test-of-none-union 179; unsound-return
  170; unsound-assignment 16; unsound-yield 3).

## Staging

1. Bring `tests/unit` into the ty measurement and staging (the current `include` excludes it);
   measure before setting any target.
2. Report each group in the proof without refusing.
3. Fix the smallest group first (D105 1, D107 21, D101 30), then the rest.
4. Each repository's strict setting is a paradigm default with a repo policy override.

## Decisions

- Stage by ignore group, smallest first.
- Strictness is a paradigm default with a repo policy override.

## Preconditions

- Budget: DR-0010/DR-0047/DR-0054 review before implementation.
- Release window: after `v0.3.0-beta.1`.

## Risks / Trade-offs

- Docstring rules touch hundreds of files; the fix pass is product code in the base
  development role and counts against the budget.
