# Proposal: release head of 0.2.0

## Why

The owner directed the formal `0.2.0` release on 2026-12-22 23:38:26 (owner-words D-197): 「推进正式
发版，你自行做最佳决策，要求全面干净彻底，追求理想终态，上位本质思考」. `dev` still carries the
version of `0.2.0-beta.18`, and an accepted requirement binds a release tag to the `VERSION` of its
tree, so the release needs its own Change before it can be tagged. DR-0053 waives the release
candidate and the 7-day adopter observation for 0.2.0 alone under that direction and names the
evidence the release carries instead: `0.2.0-beta.18` passed hosted qualification on both forges
at `75c0a7def` with no new copies-run gap, and the 0.2.0 release head carries its own full proof,
hosted qualification on both forges, rehearsal and copies run. The release is cut from accepted
dev after `release-stable-version` landed, which lets the release pipeline publish and qualify a
stable version tag.

## What Changes

- `VERSION` moves to `0.2.0`.
- `[Unreleased]` becomes the `0.2.0` entry, dated 2026-12-23, the tag's day, completed from the
  census of the Changes archived since the previous tag (`v0.2.0-beta.18`): every observable change
  gets its line, and the entry names the DR-0053 waivers and the not-qualified journeys.
- `.ethos/release.toml` records `[release.upgrade_from]` as `ethos lane upgrade-from` derives it
  after the commit that moves `VERSION`.
- `package.json` overrides `css-select` to 7.0.0 and `package-lock.json` is regenerated, so
  the locked tree resolves `domutils` 4.1.2 above the range of five advisories published on
  2026-12-22; the release cannot qualify while the dependency audit blocks on `domutils` 3.2.2.
- `docs/decisions/dr-0053-0-2-0-stable-release.md` is added, DR-0048 gains DR-0053 in its
  `updated_by` list and the applied mark, and `docs/decisions/README.md` gains the DR-0053 row.
- Under `defects/`, each entry whose repair ships in this release is deleted and named in the
  CHANGELOG entry; the entries still open keep their `since`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md`, `.ethos/release.toml`, `docs/decisions/` and
`openspec/changes/stable-0-2-0-release/`. No gate row and no requirement.
