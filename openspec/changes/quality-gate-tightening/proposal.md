# Proposal

## Why

The owner asked on 2026-12-25 (G-20) to unify, complete and tighten the quality assurance
system across the governed repositories and ETHOS. The verification audit
(`build/runtime/work/plan-team-20261224/notes/quality-gate-audit-20261225.md`) found
advisory, unarmed and unmeasured gates in ETHOS itself.

## What Changes

The tightening list is `build/runtime/work/plan-team-20261224/notes/quality-tightening-onepager-20261225.md` group A: zero-cost items where the tool or gate already exists.

Contract-document part (this role):

- A1 `.ethos/rules.toml`: make `quality-gate-governance` and `skill-portfolio-governance`
  blocking; record why `local-state-boundary` stays advisory.
- A5 `external-links`: state in the paradigm/reference text that full proof excludes
  external links and it is hosted-only.
- Paradigm baseline text: by-language baseline set, repositories may add but not remove
  gates (carried by `quality-fleet-baseline`).

Product part (base development role):

- A2 `local-install-smoke` policy `None` to `required`.
- A3 `schemas` gate into a proof set, or remove it.
- A4 `mutmut` into proof as an independent gate (single file first, then expand).
- A6 `repository-hygiene` into the default proof set.
- A7 gate efficacy ledger: add core gates (`secrets`, `dependency-vulnerabilities`,
  `repository-hygiene`, `python-types`) to `CREDITED` with marked tests.
- A8 pre-commit: add `ty` and `secrets`.
- A10 scc complexity: open complexity output as a report item in ETHOS.

Other repositories (each repository's session or 纳管回流):

- A9 strict options for tools already installed: openai-responses-proxy vulture
  100 to 80 with whitelist; di-effect `ty all = "error"`; aigw-cli thresholds
  (cyclop 25 to 15, gocognit 45 to 20, funlen 120/60 to 80/50, evaluate gocritic
  defaults); A10 aigw-cli scc complexity threshold.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-governance` (ETHOS repository rules). `skip_specs: true` while this is a draft.

## Impact

`.ethos/rules.toml`, paradigm/reference text, proof set and gate code, pre-commit config,
and the other repositories' own gate configs.
