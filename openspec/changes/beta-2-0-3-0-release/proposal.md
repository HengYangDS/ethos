# Proposal: release head of 0.3.0-beta.2

## Why

The owner chose to fix ETHOS before continuing the `history-rebuild` Change of aigw-cli
(2026-12-26). The rebuild readiness was blocked by the 0.3.0-beta.1 transform: a one-segment path
declared inside a typed span (`https://<host>:<port>/v1`) could not be transformed. Change
`rebuild-host-bound-path` repairs that transform and is accepted. The owner's standing rule R-68
moves every governed repository's pin to a new ETHOS release as soon as the release exists, so
the accepted fixes need a published release.

`dev` still carries `VERSION` 0.3.0-beta.1. An accepted requirement binds a release tag to the
`VERSION` of its tree, so the release needs its own Change before it can be tagged. The Changes
archived since `v0.3.0-beta.1` (2026-12-24) are `lane-operations`, `test-budget-step-135`,
`budget-recheck-0-3-0-beta-1-product`, `change-scope-gates`, `fast-forward-prestate-identity`,
`known-defect-entries`, `prepush-invocation-scope`, `quality-gate-rule-text` and
`rebuild-host-bound-path`. The next numbered prerelease of the 0.3.0 line is `0.3.0-beta.2`.

## What Changes

- `VERSION` moves to `0.3.0-beta.2`.
- `[Unreleased]` becomes the `0.3.0-beta.2` entry, dated 2026-12-27, the tag's day, completed from
  the census of the nine Changes archived since `v0.3.0-beta.1` and of `src/`, `system/` and
  `docs/reference/`: every observable change gets its line, and the entry names the journeys the
  target does not qualify and the releases it upgrades from.
- `.ethos/release.toml` records `[release.upgrade_from]` as `ethos lane upgrade-from` derives it
  after the commit that moves `VERSION`.
- Under `defects/`, the one entry whose repair ships in this release
  (`prepush-hook-revalidates-attestation-set`) is deleted and named in the CHANGELOG entry.
- `src/ethos/contracts/codes/gaps.toml` registers `unknown_rule_consumes`, the rule-set
  compilation gap that `change-scope-gates` emits for a consumer declaration naming an unknown
  rule id; the independent review found it unregistered.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md`, `.ethos/release.toml`, the deleted defect entry
`prepush-hook-revalidates-attestation-set`,
`src/ethos/contracts/codes/gaps.toml` and `openspec/changes/beta-2-0-3-0-release/`. No gate row
and no requirement.
