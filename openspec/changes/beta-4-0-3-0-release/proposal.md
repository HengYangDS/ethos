# Proposal: release head of 0.3.0-beta.4

## Why

The accepted Change `planning-draft-acceptance` (1 January 2027) repairs spec-free acceptance for
a Change whose OpenSpec schema declares no tasks artifact. Under the owner's standing rule R-68
every governed repository's pin moves to each new ETHOS release as soon as the release exists,
so the accepted fix needs a published release. `dev` still carries `VERSION` 0.3.0-beta.3; an
accepted requirement binds a release tag to the `VERSION` of its tree, so the release needs its
own Change before it can be tagged.

The Changes archived since `v0.3.0-beta.3` (2026-12-28) are `di-effect-feedback-fixes`,
`budget-recheck-0-3-0-beta-3`, `commit-range-superseded-history`, `product-budget-step-100`,
`supply-advisory-lock-refresh`, `plan-wording-three-powers`, `release-guide-journey-previous-tags`,
`commit-type-style`, `index-patch-header-scope`, `landing-sequence`, `ci-mise-action-pin`,
`lifecycle-names-notice`, `history-rebuild-twins`, `docs-role-home-gate`,
`signature-result-plan-digest` and `planning-draft-acceptance`. The next numbered prerelease of
the 0.3.0 line is `0.3.0-beta.4`.

## What Changes

- `VERSION` moves to `0.3.0-beta.4`.
- `[Unreleased]` becomes the `0.3.0-beta.4` entry, dated 2027-01-01, the tag's day, completed from
  the census of the Changes archived since `v0.3.0-beta.3` and of `src/`, `system/` and `docs/`.
- `.ethos/release.toml` records `0.3.0-beta.3` under `[release.upgrade_from]` as
  `ethos lane upgrade-from` derives it after the commit that moves `VERSION`.
- Under `defects/`, the two entries whose repairs ship in this release
  (`lane-format-paths-takes-one-path`, `docs-decision-execution-content-false-positives`) are
  deleted and named in the entry.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

- `VERSION`, `CHANGELOG.md`, `.ethos/release.toml`, `defects/` (two entries deleted) and this
  Change.
- No source, gate or specification changes.
