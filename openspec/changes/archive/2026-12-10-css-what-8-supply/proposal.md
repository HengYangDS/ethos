## Why

`css-what` 7.0.0 carries three moderate advisories — GHSA-4x64-245j-54h4
(scope escape), GHSA-2xp8-p559-r942 and GHSA-9j36-46c5-8qff (stack exhaustion
while parsing or serializing deeply nested selectors) — whose affected ranges
end below 8.1.0. The package arrives through `svgo` 4.1.0, both as its direct
dependency and through `css-select` 6.0.0. Since the advisories appeared the
dependency gate refuses every head with
`proof_dependency_acceptance:unapproved_or_expired_findings`, naming these three
subjects and nothing else.

## What Changes

- Add `css-what: 8.1.0` to the repository's npm `overrides`.
- Relock `package-lock.json` so the override resolves, and keep the rest of the
  tree as it is.

## Capabilities

### New Capabilities

None. The change moves one dependency inside its existing owner.

### Modified Capabilities

None. No requirement text changes.

## Impact

`package.json` and `package-lock.json`. `svgo` and `css-select` keep their
declared major lines; only the `css-what` their ranges resolve to moves.
