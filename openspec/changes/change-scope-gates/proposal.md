# Proposal

## Why

`ethos plan --changed` selects gates by matching changed paths against rules' `path_globs`
(`matching_rule_gates` in `src/ethos/application/plan.py`). A changed path that matches no rule
contributes no gate, and a repository has no way to say that a change to one path requires the
gates of the rules whose subjects consume it. Each repository therefore writes its own scope
script: archify's `scripts/ci-scope.mjs` carries hand-written consumer flags such as
`sharedRenderChanged` and `own('erd'); own('class')` beside a fail-closed default. The ruler is
the same in every repository and only ETHOS can own it once.

DR-0035 places selection from recorded facts after 0.2.0, which was released on 2026-12-23. The
owner agreed on 2026-12-24 that the dependency closure and the fail-closed fallback belong in
ETHOS and that archify is the first place to try them.

## What Changes

- A changed path that matches no active rule selects the complete gate set for the repository
  (the gate set a full proof runs), and the plan names every such path. A rule compilation gap
  does the same.
- A rule's required gate that does not resolve to a declared gate is a compilation gap; rule
  matching no longer skips an unresolved gate silently.
- A rule may declare the rule ids whose subjects it consumes. A changed path that selects a rule
  selects, transitively, every rule that consumes it; each selected gate carries the rule and
  the direct match or consumer edge that selected it.
- A consumer declaration that names an unknown rule id is a compile gap and selects the complete
  gate set.
- `ethos plan --changed --json` reports, for each required gate, why it was selected, and reports
  the scope state: narrowed, complete because of unmatched paths, or complete because of
  compilation gaps.
- A read-only shadow comparison against archify's `scripts/ci-scope.mjs` over recently merged pull
  requests confirms ETHOS selects a superset of archify's gates.

No API, schema or stored-data break. Gate selection becomes closed: a rule whose required gate
is declared in the repository's gate set but was not among the starter rules' gates now selects
that gate, and unmatched paths, compilation gaps or consumer declarations select additional
gates.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `quality`: gate selection fails closed on unmatched paths and compilation gaps, and closes over
  declared consumer relationships.
- `command-plane`: `ethos plan --changed --json` reports the scope state and the selection reason
  of each required gate.

## Impact

- `src/ethos/contracts/rules.py`, `system/schemas/kernel/rule.schema.json` and
  `src/ethos/repository/policy/rules/compile.py` for the declared consumer field, its schema and
  its validation; `src/ethos/application/plan.py` for selection and its report;
  `openspec/config.yaml` rule guidance only if the field needs a rule sentence.
- The command reference for `ethos plan --changed`.
- Not here: replacing archify's `scripts/ci-scope.mjs`, which stays the authority for archify's
  CI until its own Change retires it; deriving consumer edges from parsed imports, which no
  repository declares yet; and changing which gates a full proof runs.
