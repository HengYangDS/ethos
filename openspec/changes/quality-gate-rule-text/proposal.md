# Proposal

## Why

G-20 (2026-12-25) asks to tighten the quality system, and the verification audit
(`build/runtime/work/plan-team-20261224/notes/quality-gate-audit-20261225.md`) found gates that
exist without rule text. Row A5: the `external-links` gate is registered in
`system/repository-gates.toml` but belongs to no proof set and runs only in hosted CI, which
searching the paradigm for does not reveal. Row A10: the scc size and complexity capability has
no rule text; `quality-gate-tightening` task 2.1 assigns both texts to the contract-document
role.

## What Changes

- `repository-paradigm`: two requirements. External link checking stays hosted: the
  `external-links` gate runs in its hosted CI job only and is excluded from the default and
  full proof sets. The scc gate reports complexity and has one owner: its complexity output is
  a report item that never refuses a repository alone, and the capability runs through one
  ETHOS adapter with `.config/checks/scc/scc.toml` as its only repository policy input.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: adds the hosted-only external-links requirement and the scc
  complexity report requirement.

## Impact

`openspec/specs/repository-paradigm/spec.md` only. No code, test, gate or declaration
changes; the scc adapter itself belongs to `quality-dead-code-and-size`.
