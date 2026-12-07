# Proposal: changelog-entry-truth

## Why

Two facts in `CHANGELOG.md` are wrong at `dev` = `083a3616e`. A breaking change that landed after the
`v0.2.0-beta.14` tag, `release-tag-argument-removal`, has no `[Unreleased]` line, so the next release
entry would never tell a reader that `ethos land --release` stopped accepting `--tag`. And the
`[0.2.0-beta.14]` section is dated 2026-12-08 while its tag was created 2026-12-07 13:45:45 +0800 and
its release day ran that afternoon; both entries before it are dated the day their tag was created.

## What Changes

- `[Unreleased]` gains one `Removed` bullet: `ethos land --release` no longer accepts `--tag`, the tag
  always derives from the committed version, and an adopter whose own workflow still passes the option
  has it refused.
- `[0.2.0-beta.14]` is dated 2026-12-07, the day its tag was created and its release ran.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. `CHANGELOG.md` is a release record, not a specification; no requirement text changes, so
`skip_specs: true` applies.

## Impact

`CHANGELOG.md` alone. The Change states no product behaviour that it introduces or removes: it records
what already landed, and corrects one date.
