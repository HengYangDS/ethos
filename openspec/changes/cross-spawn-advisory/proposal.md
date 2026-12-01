# Proposal

## Why

GHSA-ghv9-86vm-4v8m (CVE-2026-137199, critical), published on 2026-12-01, reports a command
injection in cross-spawn from 7.0.0 and before 7.1.0 when it spawns a batch file on Windows.
`@fission-ai/openspec` 2.2.0, its registry's latest release, pins cross-spawn 7.0.6 exactly, and
ESLint and foreground-child accept that version, so the product npm lock holds one cross-spawn
7.0.6 as a production dependency. cross-spawn has releases that fix the advisory, so from that day
the dependency gate blocks every full proof on `dev`, the release proof of 0.2.0-beta.13 included.

## What Changes

- `package.json` overrides cross-spawn with 7.1.2 for the whole tree, and the product lock is
  re-resolved with the locked npm so that its one cross-spawn entry is 7.1.2. No other lock entry
  changes.
- The audit policy loses its two acceptances, of the glob 13.0.6 and the minimatch 10.2.5 that npm
  12.2.3 bundles. Each binds the lock that it was written for and names its own end, the next
  supply move after the move to OpenSpec 2.2.0, which this is. The known-defect entry for the
  bundled copies names the third advisory that glob 13.0.6 has had since 2026-12-01 and no longer
  speaks of an acceptance.
- The quality fixture's Python lock declares the repository's two environments, macOS and Linux,
  as the repository's own lock has since Windows support was removed. It loses its 15 Windows
  wheels and colorama, which only Windows installs, and an architecture test holds the fixture's
  environments to the repository's.
- The CI supply image is rebuilt from the moved locks and bound in the CI model.
- `[Unreleased]` gains a Security note, and its line on the two acceptances says what holds now.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This changes the locked supply; `skip_specs: true` applies.

## Impact

`package.json`, `package-lock.json`, the audit policy, one known-defect entry, `CHANGELOG.md`, the
quality fixture's `pyproject.toml` and `uv.lock` and one architecture test change, and so does the
image binding in `.config/ci/pipeline.cue` with its GitLab projection.
OpenSpec 2.2.0, ESLint and foreground-child run with cross-spawn 7.1.2. Releases through
0.2.0-beta.12 lock cross-spawn 7.0.6. The affected code runs only on Windows, which ETHOS no longer
supports from 0.2.0-beta.13 on, and that release carries the override.
