# Proposal

## Why

The Python that ETHOS's own toolchain installs comes from python-build-standalone build 20261110.
Build 20261201 is the newest one that has been out for more than a week, and four governed
repositories already run it (filmkit, symphron, rethinking-work and ddwg-essentials-film), so
ETHOS's own development and proof run an older interpreter build than they do.

## What Changes

- The Mise lock's four Python rows (linux-arm64, linux-x64, macos-arm64 and macos-x64) move from
  build 20261110 to build 20261201 of CPython 3.14.10, with the checksums the release publishes.
- The declared Python version stays `3.14.10`, and the `requires-python` range stays
  `>=3.14,<3.15`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. No specification names an interpreter build, so `skip_specs: true` applies.

## Impact

- `.config/mise/mise.lock` only. The released runtime's own interpreter is out of scope: it comes
  from the release's build, not from this lock.
- Build 20261208 (published 2026-12-09) is not taken here; it waits until it has been out for a
  week.
