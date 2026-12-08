# Proposal

## Why

The owner asked on 2026-12-08 that every ETHOS-governed repository's supply move to its latest
stable release, under his standing decision of 2026-11-29 that pinned third-party sources go to
the latest stable now while the 24-hour release-age bound stays. ETHOS's own supply is behind on
four surfaces: two npm overrides, the npm and Python locks, two Mise tools plus the hosted CI's
Mise pin, and two GitHub Actions.

## What Changes

- npm overrides in `package.json` move `glob` 15.0.0 → 15.0.2 and `tar` 8.0.4 → 8.1.4.
  `tar` 8.1.5 was published inside the 24-hour bound when the resolver ran and stays for the
  next refresh. The bound is rolling — the time of the run less 24 hours — so it is read at each
  resolution, not fixed at an earlier measurement. `cross-spawn` stays at 7.1.2: 8.0.0 is an ES
  module with named exports only, and its consumers call `require("cross-spawn")` as a function
  and `cross-spawn.sync()`, which the major breaks. `minimatch` 11.0.10 is current (11.0.11 was
  published inside the bound).
- `package-lock.json` re-resolves through the native npm resolver with that floor in effect; the
  resolver moved 30 of 556 entries, added none, and removed `proxy-from-env` because `axios`
  1.22.0 no longer depends on it.
- `uv.lock` re-resolves with `uv lock --upgrade` under the lock's own settings (`exclude-newer`
  24 hours, `prerelease = "disallow"`, the `complexipy<9` constraint) and moves 15 of 116
  packages. The repository holds each direct floor in `pyproject.toml` equal to its locked
  version, so the seven direct dependencies among them (`cyclopts`, `fastmcp`, `filelock`,
  `semver`, `uv`, `hypothesis`, `ty`) raise their floors to the moved versions.
- `.config/mise/config.toml` and `.config/mise/mise.lock` move `uv` 0.13.12 → 0.13.13 and
  `vale` 3.29.0 → 3.30.0 through `mise upgrade --bump`, so the declared release age binds. `node`
  26.14.0, `python` 3.14.10, `cue` 0.18.0, `go` and `actionlint` are current.
- The hosted CI's Mise pin moves `jdx/mise` 2026.11.14 → 2026.12.4 wherever the repository names
  it, with that release's four platform digests recorded for the bootstrap check.
- GitHub Actions move `astral-sh/setup-uv` v10.3.3 → v10.4.2 and `jdx/mise-action` → v5.5.0,
  pinned by the commit SHA the repository already requires.
- The CI supply image is rebuilt, because the Dockerfile hashes `package-lock.json`, `uv.lock`,
  the Mise configuration and the CI projection policy among its inputs; any change to them makes
  the bound image stale and every GitLab job would refuse the head. `.config/ci/pipeline.cue`
  rebinds the published digest and the commit it was built from, and `.gitlab-ci.yml` re-renders
  to them.
- `.config/checks/dependency-vulnerabilities/policy.toml` dispositions are rebound to the moved
  locks' `lock_sha256`, as every earlier lock move did, and `CHANGELOG.md` records the refresh.

Not breaking: no product code, no observable obligation and no declared floor of a direct pin
changes; the npm and Python moves are patch and minor releases, and the Mise and Action moves
only change the tools that build and check the repository.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The supply moves change versions, not behavior, so `skip_specs: true` applies.

## Impact

`package.json`, `package-lock.json`, `pyproject.toml`, `uv.lock`, `.config/mise/config.toml`,
`.config/mise/mise.lock`, `.config/checks/ci-projection/policy.toml`, the CI configuration that
names the Mise version and the two Actions, `.config/ci/pipeline.cue` with the regenerated
`.github/workflows/ci.yml` and `.gitlab-ci.yml`, `.config/checks/dependency-vulnerabilities/policy.toml`,
`CHANGELOG.md`, and this Change. The
release head moves, so the next release's day records seal at this Change's landing.
