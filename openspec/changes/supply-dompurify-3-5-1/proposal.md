# Proposal

## Why

On 2026-12-04 the dependency evaluation reports one blocking finding at the candidate's head:
GHSA-hrxw-jjj6-2g2j (high) names `dompurify` below 3.5.0, and the npm lock resolves 3.4.18
through `@allurereport/web-commons`'s `^3.4.17`. The dependency gate last passed at `b0d2c79e` on
2026-11-30, so the advisory appeared after that pass. The gate blocks findings a stable release
fixes, and the release audit re-runs at the 0.2.0-beta.13 tag, planned for 2026-12-05 00:05: the
finding would stop the tag.

`dompurify` 3.5.1 is the registry's latest release, published 2026-12-02 11:06 UTC, satisfies the
parent's `^3.4.17`, and is older than the 24-hour release-age bound. Releases through
0.2.0-beta.12 lock 3.4.18, which the advisory names.

## What Changes

- `package.json` pins `dompurify` at 3.5.1 in `overrides`, beside the other exact supply pins, and
  `package-lock.json` resolves it through the native npm resolver; the lock diff is confined to
  the `dompurify` entries.
- The two production-release dispositions in `.config/checks/dependency-vulnerabilities/policy.toml`
  are rebound to the moved lock's `lock_sha256`, carrying the owner's 2026-11-29 choice to keep the
  accepted records across a moved lock. Their artifact, scope, approval and expiry are unchanged.
- `CHANGELOG.md` records the fix under the 0.2.0-beta.13 security section.

Not breaking: no product code and no observable obligation change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The lock moves within a parent's declared range and the product's behavior is unchanged, so
`skip_specs: true` applies.

## Impact

`package.json`, `package-lock.json`, `.config/checks/dependency-vulnerabilities/policy.toml`,
`CHANGELOG.md`, and this Change. The release head moves from `6b5482cfe` to this Change's landing,
so the release-day chain re-seals at the new head; that work is the Workflow follow-up of
`tasks.md`, not a task of this Change.
