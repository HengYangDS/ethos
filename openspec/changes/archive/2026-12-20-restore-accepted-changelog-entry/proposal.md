# Proposal

## Why

The `ethos lane refresh-base` rebase that moved `work/20261220-restore-accepted-ref` onto
`0.2.0-beta.17` replayed the changelog hunk of `fix(lane): restore an accepted ref to its latest
attested head` against the released `0.2.0-beta.17` Fixed section, because the surrounding lines
matched there. The committed entry therefore credits the fix to a release that does not contain it.
The archived Change `restore-accepted-to-attested-head` admits no material edit outside its archive
commit, so the correction lands under a Change of its own.

## What Changes

- Move the `ethos lane restore-accepted` entry from `0.2.0-beta.17` back under `[Unreleased]`
  `### Fixed`, where the implementation commit first placed it before the refresh.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The change edits the changelog only.

## Impact

- One file, `CHANGELOG.md`. No code, contract or specification changes.
