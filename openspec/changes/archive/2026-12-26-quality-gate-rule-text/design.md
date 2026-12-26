# Design

## Context

See proposal.md. The `external-links` gate is declared in `system/repository-gates.toml` with
`profile = "hosted"` and `network_policy = "required"`, in neither `[proof_sets] default` nor
`full`; the CI projection runs it as its own hosted job (`external link health` on GitHub,
`ethos:external-links` on GitLab). The scc capability is designed in
`quality-dead-code-and-size`: scc complexity is an approximation comparable only within one
language, so it is reported first and a per-language budget follows from the report pass.

## Goals / Non-Goals

Goals: state in the paradigm that `external-links` is hosted-only and excluded from full proof,
and that scc complexity is a report item owned by one ETHOS adapter.

Non-Goals: no product code, no gate policy change, no complexity threshold, no second
implementation of the scc gate.

## Decisions

- **The external-links rule is a single-gate rule.** Other gates whose `network_policy` is
  `required` (`dependency-vulnerabilities`, `release-sbom`, `secrets`) are members of the full
  proof set, so a general rule over network policy would be false; the requirement names the
  `external-links` gate.
- **Complexity is reported, not refused.** The requirement states the report item and the one
  owner; a complexity threshold enters only through the Change that sets it from measured
  readings.
- **One owner.** The repository declares policy in `.config/checks/scc/scc.toml` and runs no
  script of its own.

## Risks / Trade-offs

- [The requirement names the gate id and directory] -> both are already public declarations;
  a rename changes the requirement with its declaration.
