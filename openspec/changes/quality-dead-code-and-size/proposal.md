# Proposal

## Why

The owner asked on 2026-12-25 whether governed repositories still run scc, dead-code
removal and other quality tools, and said they belong in the quality assurance system. A
read-only survey of the 19 governed repositories and ETHOS (evidence:
`build/runtime/work/plan-team-20261224/notes/quality-tool-inventory-20261225.md`) found:

- A dead-code check exists in three repositories, with three different tools:
  architecture-publisher runs knip 6.53.0; openai-responses-proxy runs vulture 2.16;
  aigw-cli enables golangci-lint 2.16.0 `unused`. The other sixteen governed repositories and
  ETHOS have none. Ruff `F` rules and ESLint catch unused imports and locals within a file,
  not dead modules or exports across files.
- scc is a gate only in aigw-cli, where `.config/checks/scc/policy.toml` holds per-file
  budgets of 500 code lines and 500 specification lines, run by `tools/ci/size.go`. ETHOS
  uses scc only as the source-budget cross-check (`tools/ci/hosted_verification.py:99`,
  version 4.1.0). The other seventeen repositories have none.
- ETHOS has 23 `.config/checks` gates and the `code_quality` static-analysis and behaviour
  reports for Python, Go, JavaScript and scripts; none analyses dead code.

## What Changes

Candidates, none decided:

- **Dead-code checks at the repository layer.** A repository declares the tool for its
  languages in `.config/checks/<tool>/` and its own `[[proof.gates]]`, the placement
  `docs/governance/adoption-contract.md:33` gives repository-owned checks. The paradigm
  names the recommended tool per language (Python vulture; JavaScript/TypeScript knip; Go
  golangci-lint `unused` or `deadcode`), and each repository with such a language declares
  the check or records why it does not.
- **Dead-code checks in the product's `static-analysis` axis.** The `code_quality` static
  report accepts a repository-declared dead-code tool, so the result counts in the proof's
  static-analysis axis instead of a repository-private script. This is product code in the
  base research role.
- **scc.** Not a member of the uniform quality set: code volume is ETHOS source-budget's
  dimension, and a repository that wants a per-file size budget may declare scc as aigw-cli
  does. The ETHOS scc cross-check stays as it is.
- **Default and scope.** A declared check reports first and refuses later; a language with a
  recommended tool becomes a uniform requirement once the reporting state shows no false
  positives across the repositories that use it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

`repository-paradigm` (the quality tool standard) and `quality` if the static-analysis axis
accepts repository-declared tools. `skip_specs: true` while this is a draft.

## Impact

Repository `.config/checks` and profile gate declarations, the paradigm text, and possibly
the `code_quality` adapter and the quality spec. No tool is built; the tools exist and their
versions come from each repository's lock. The fleet-wide rollout stays with each
repository's session.
