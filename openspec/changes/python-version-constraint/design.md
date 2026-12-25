# Design — WITHDRAWN

## Context

Withdrawn on 2026-12-25 21:24: the owner said C-47 is 「这是配置要求，不是让你 hardcode 进底座里」.
The rule must not be written into the ETHOS product, paradigm default rules or a gate.
C-47 stays a per-repository configuration requirement, applied by 纳管回流 in each
repository's rebind Change, including `web-ingestion-benchmark` in its first batch.

## Goals / Non-Goals

Goals: none; this Change is withdrawn and must not land. Non-goals: any ETHOS rule, gate
or `status` check for `requires-python`.

## Decisions

- Withdraw this Change; keep the 20-governed-repository count corrections in
  `quality-dead-code-and-size`, `quality-security-and-supply` and
  `quality-fleet-baseline` (still valid).

## Preconditions

- None; nothing in this Change is to be implemented.

## Risks / Trade-offs

- None; no code or rule was landed.
