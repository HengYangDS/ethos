# Proposal

## Why

The owner asked on 2026-12-04 that the whole ETHOS tool supply move to the latest stable
release, OpenSpec with the rest, and confirmed the same day that an exact pin kept for a reason
moves to the latest stable once that
reason is lifted. Four movement groups are behind the newest admitted release (every candidate
older than the 24-hour release-age bound):

- npm direct pins: `@fission-ai/openspec` 2.2.0 → 2.3.0, `eslint` 10.15.0 → 10.16.0, `globals`
  17.14.0 → 17.15.0, `markdownlint-cli2` 0.24.1 → 0.24.2, `prettier` 3.10.1 → 3.10.2.
- npm overrides: `glob` 14.0.6 → 15.0.0 and `minimatch` 11.0.9 → 11.0.10. `cross-spawn` stays at
  7.1.2: 8.0.0 is an ES module with named
  exports only, and its consumers (`eslint`, `foreground-child`, `@fission-ai/openspec`) call
  `require("cross-spawn")` as a function and `cross-spawn.sync()`; the major breaks all three.
  `tar` stays at 8.0.4: 8.1.2 was published 2026-12-03T20:35Z, inside the 24-hour bound until
  2026-12-04T20:35Z.
- the Python lock: 19 packages behind their newest release admitted by `exclude-newer = "24 hours"`
  (for example `cryptography` 50.0.2 → 51.0.0, `uvicorn` 0.54.0 → 0.55.0, `ruff` 0.17.5 →
  0.17.6), within the declared Python 3.12–3.14 support line.
- Mise tools: `node` 26.13.1 → 26.14.0, `uv` 0.13.10 → 0.13.12, `cue` 0.17.1 → 0.18.0. `python`
  stays at 3.14.10: 3.15.2 is outside the declared 3.12–3.14 support.

Before this change nothing compares the pins to the newest admitted release on any schedule,
which is why the owner has asked for the supply refresh repeatedly; this Change moves the supply
once and records each remaining pin with its lift condition, and the `supply-currency-verb` Change
gives the comparison its owner.

## What Changes

- `package.json` and `package-lock.json` move the five direct pins and the two override moves
  through the native npm resolver; the lock diff is confined to the moved entries and their
  transitive additions.
- `uv.lock` re-resolves with `uv lock --upgrade` under the lock's own settings (`exclude-newer`
  24 hours, `prerelease = "disallow"`, `complexipy<9` constraint).
- `.config/mise/config.toml` and `.config/mise/mise.lock` move the three tools, the lock through
  `mise upgrade --bump` so the 24-hour `minimum_release_age` binds the resolution.
- `.config/checks/dependency-vulnerabilities/policy.toml` dispositions are rebound to the moved
  lock's `lock_sha256`, as every earlier lock move did.
- `CHANGELOG.md` records the refresh under the unreleased section.

Not breaking: `@fission-ai/openspec` 2.3.0 keeps every CLI command and profile and its new
lifecycle hooks stay inert without a `lifecycle:` block in `openspec/config.yaml`, which this
repository does not declare; ETHOS's OpenSpec adapter reads the declared version from
`package.json`, so the identity checks follow the pin. No product code and no observable
obligation change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. Each direct pin and its declared floor moves to the version the resolver writes (the
repository's dependency-hygiene rule binds the two), and the product's behavior is unchanged,
so `skip_specs: true` applies.

## Impact

`package.json`, `package-lock.json`, `uv.lock`, `pyproject.toml`, `.config/mise/config.toml`,
`.config/mise/mise.lock`, `.config/checks/dependency-vulnerabilities/policy.toml`,
`.config/ci/pipeline.cue`, `.config/ci/verification.cue`, `.config/ci/supply/Dockerfile`, `.github/workflows/ci.yml`,
`.gitlab-ci.yml`, `tools/ci/delivery/acceptance/effect.py`,
`tests/architecture/test_ci_provider_projections.py`, the two `tests/fixtures/quality-sample`
lock inputs, `CHANGELOG.md`, and this Change. The release head moves, so the 0.2.0-beta.13
release-day chain re-seals at this Change's landing; that work is the Workflow follow-up of
`tasks.md`.
