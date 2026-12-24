# Design

## Context

Owner G-20 (2026-12-25); audit `quality-gate-audit-20261225.md`. Priority (4), draft only.

## Goals / Non-Goals

Goals: two ETHOS rules advisory to required; record why one stays advisory. Non-goals: new rules.

## Decisions

- `quality-gate-governance` and `skill-portfolio-governance`: advisory to required.
- `local-state-boundary`: stays advisory; the rule text names why (it depends on host
  state outside the repository and a failure there is reported, not a proof failure).

## Preconditions

- Before making the two rules required, confirm the gates behind them (`repository-audit`
  for `quality-gate-governance`, `skills` for `skill-portfolio-governance`) both pass on
  the current head.
- Before writing the `local-state-boundary` reason into the rule text, check it once
  against the rule definition: the rule has subject `local-state-truth-boundary`,
  required gate `generated-artifacts`, evidence `generated_artifact_topology`, and
  path globs on `topology.toml`, `topology.py` and `artifacts.py`; the reason text must
  match that definition.
- Release window: after `v0.3.0-beta.1`.

## Risks / Trade-offs

- An existing warning can become a failed full proof; the landing candidate will show it.
