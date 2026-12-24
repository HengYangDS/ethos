# Proposal

## Why

G-20 (2026-12-25) asks for advisory rules to become required. The audit found all three
ETHOS rules in `.ethos/rules.toml` are advisory: `local-state-boundary`,
`quality-gate-governance`, `skill-portfolio-governance`.

## What Changes

Priority (4) of the follow-up list in `quality-dead-code-and-size`; draft only.

- Contract-document role: move `quality-gate-governance` and `skill-portfolio-governance`
  to required; write the reason `local-state-boundary` stays advisory into the rule text.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-governance` (ETHOS repository rules). `skip_specs: true`.

## Impact

`.ethos/rules.toml` only; no product code. Precondition: first confirm the gates behind
the two rules (`repository-audit` for `quality-gate-governance`, `skills` for
`skill-portfolio-governance`) both pass today; the change lands after `v0.3.0-beta.1`;
the first full proof on the landing candidate shows whether any repository trips the
two newly required rules.
