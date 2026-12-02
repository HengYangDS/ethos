# Proposal

## Why

GHSA-25mm-r35j-6hgm (CVE-2026-140252, high), published on 2026-12-01 at 19:27 UTC, reports that the
synchronous extraction of node-tar never completes once an entry has failed. It names every tar
release from 7.5.22 to below 8.0.0, and 8.0.0 is the first fixed release. The product lock holds tar
7.5.24 for `skills` 1.8.1, a dependency of OpenSpec 2.2.0. `skills` declares `tar ^7.5.22`, a range
that holds no fixed release. `skills` 1.9.1, its latest release, declares the same range, and every
OpenSpec release that depends on `skills` pins 1.8.1. The dependency gate blocks on a finding that a
stable release fixes and no record accepts, so it blocks the full proof of every head that holds
this lock, the release proof of 0.2.0-beta.13 included.

## What Changes

- `package.json` overrides tar with 8.0.4 for the whole tree, and the product lock is re-resolved
  with the locked npm under the repository's release age. `node_modules/tar` becomes 8.0.4, and the
  four entries that only tar 7 required leave the lock.
- The two acceptances of the audit policy are rebound to the moved lock; their artifact, scope and
  expiry are unchanged. The known-defect entry for the copies that npm bundles names the bundled
  tar and the two advisories published since it was written.
- The CI supply image is rebuilt from the moved lock and bound in the CI model.
- `[Unreleased]` gains a Security note, and its lines on the acceptances follow the lock.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. This changes the locked supply; `skip_specs: true` applies.

## Impact

`package.json`, `package-lock.json`, `.config/checks/dependency-vulnerabilities/policy.toml`,
`defects/npm-bundled-glob-minimatch-advisories.md` and `CHANGELOG.md` change, and so does the image
binding in `.config/ci/pipeline.cue` with its GitLab projection. `skills` calls tar in one place,
the asynchronous extraction of a skill archive; the advisory names the synchronous one. No release
locks tar 7.5.24: it entered the lock with OpenSpec 2.2.0, after 0.2.0-beta.12. Every release tag
locks an npm that bundles tar 7.5.22.
