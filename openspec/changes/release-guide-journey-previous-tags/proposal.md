# Proposal

## Why

On 2026-12-26 the f-step independent journey dispatch of `v0.3.0-beta.1` passed
`journey_previous=0.2.0,0.2.0-beta.14,...` without the `v` prefix and failed with
`release_journey_previous_invalid:0.2.0` (`tools/ci/delivery/acceptance/acquisition.py:44`
requires the tag form `v<major>.<minor>.<patch>`). The guide's line on `journey_previous`
said only "name them, comma-separated" and did not say the names are tag names with the
`v` prefix.

## What Changes

- Contract-document role: `docs/guides/release-and-publication.md` names the entries in
  `journey_previous` as tag names with their `v` prefix (for example `v0.2.0`).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None; documentation text only. `skip_specs: true`.

## Impact

One sentence in `docs/guides/release-and-publication.md`; no product code, gate or rule.
