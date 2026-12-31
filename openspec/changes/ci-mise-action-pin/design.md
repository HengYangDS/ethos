# Design

## Context

See proposal.md - Why. The pin is one literal in `.config/ci/verification.cue`, the shipped
model from which adopters render their GitHub verification job. `actions/checkout`,
`actions/upload-artifact`, `astral-sh/setup-uv` and `docker/login-action` are pinned the same
way in the same file. `policy.supply.mise_version` is each repository's own Mise version, not
the action pin.

## Goals / Non-Goals

**Goals:**

- Pin `jdx/mise-action` at v5.8.0 by its full commit in the shipped CI model, and pass the
  full precheck at the committed head.

**Non-Goals:**

- No new declaration or parameter for the action pin (`mise_action_version` is rejected: the
  pin belongs to the model, not to a repository's supply).
- No change to the other action pins or to `.config/mise/config.toml`.
- No adopter repository file is edited; adopters re-render from the model.

## Decisions

- Move the literal in the model. The model is the single owner of the pin; the v5.8.0 commit
  is the tag's own object (`52c224d3fd1306f28093070a2459b5ad26d3fcf7`), as the previous pin was
  the v5.7.0 tag object.
- Refresh cadence follows ETHOS's own supply refresh (latest stable release), not a per-repo
  schedule.
- Take v5.8.0 only after the 24-hour release-age bound: published 2026-12-28T20:30:48Z, read
  2026-12-31.

## Risks / Trade-offs

- [v5.8.0 changes mise-action behavior the verification job relies on] -> the full precheck
  and the proof exercise the model's projections; a gap found there is repaired before the
  move lands.
- [An adopters' generated workflow still names v5.7.0 until it re-renders] -> the adopter's
  own projection step moves it; no adopter file is in this Change.
