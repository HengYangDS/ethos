# Design

## Context

Owner instruction G-20 (2026-12-25 06:05), C-46 (common parts sink into ETHOS), and the
verification audit (`build/runtime/work/plan-team-20261224/notes/quality-gate-audit-20261225.md`).
Priority (1) of the follow-up list in `quality-dead-code-and-size`; draft, not implemented.

## Goals / Non-Goals

Goals: turn on gates ETHOS already has (A2, A3, A4, A5, A6, A7, A8, A10 report). Non-goals: new tools, strictness changes (priority 2), rule state changes (priority 4).

## Architecture (C-46)

ETHOS provides the gate adapters and the proof set; a repository declares only policy in
`.config/checks/<tool>/` and its profile's `[[proof.gates]]` names the baseline gates as
required. Activation is an ETHOS profile change, not a repository script.

## Items and ownership

| Item                   | Contract-document role (this Change)                                                                                                                 | Base development role (product wiring)                                                                            |
| ---------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| A5 external-links      | paradigm/reference text: hosted-only, excluded from full proof                                                                                       | none                                                                                                              |
| A2 local-install-smoke | none                                                                                                                                                 | policy `None` to `required`                                                                                       |
| A3 schemas             | none                                                                                                                                                 | into a proof set, or remove                                                                                       |
| A4 mutmut              | none                                                                                                                                                 | into proof as an independent gate, single file first                                                              |
| A6 repository-hygiene  | none                                                                                                                                                 | into the default proof set                                                                                        |
| A7 efficacy ledger     | none                                                                                                                                                 | add `secrets`, `dependency-vulnerabilities`, `repository-hygiene`, `python-types` to `CREDITED` with marked tests |
| A8 pre-commit          | none                                                                                                                                                 | add `ty` and `secrets`                                                                                            |
| A10 scc report         | rule text only: complexity output is a report item; the gate and its single owner are in `quality-dead-code-and-size`, no second implementation here | none                                                                                                              |

## Decisions

- Each item is an ETHOS profile or pre-commit change; no repository script.
- Report first, then refuse.

## Preconditions

- Budget: A2–A8 change product gate code and tests and will meet the product 1,020
  free and tests 393 free lines; the DR-0010/DR-0047/DR-0054/DR-0056 review, or a scope
  cut, comes before implementation; no overrun carried.
- A10 is rule text only; the scc gate and its single owner live in
  `quality-dead-code-and-size`.
- Release window: lands after `v0.3.0-beta.1`.

## Risks / Trade-offs

- Making these gates required can fail an existing full proof on first run; the landing
  candidate shows which.
