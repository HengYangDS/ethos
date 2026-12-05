# Proposal

## Why

`v0.2.0-beta.13` (commit `67e87340b`) records `@fission-ai/openspec` 2.3.0 in `package.json` and
`package-lock.json`, while the release note generated from the changelog's 0.2.0-beta.13 section
says the embedded CLI moves from 2.0.0 to 2.2.0 and counts eight added packages. Read at the tag on
2026-12-05, the lock holds four packages the note does not name (`node_modules/@fission-ai/openspec/
node_modules/chalk` 6.0.1, `nostics` 1.4.0, `skills` 1.9.0, `tar` 8.0.4) and no `lru-cache` 11.5.3
or `minipass` 7.1.3 that 0.2.0-beta.12 held; the note describes an intermediate step of the same
supply move. The tag's `[Unreleased]` held three entries — that step and the two changes that came
with it — although the release contains all three.

## What Changes

- `[Unreleased]` gains a `Fixed` entry that corrects the 0.2.0-beta.13 entry, names the tag's
  `package.json` and lock as the authority, and does not restate a package count.
- The supply entry and its two companion entries — the `verification.cue` label-alias drop and
  the quality fixture's lock cutoff — move from `[Unreleased]` into the 0.2.0-beta.13 section,
  where the release that contains them belongs.
- `defects/` gains the defect, its cause and its workaround.
- The published GitHub release page keeps its original text and carries a dated correction appended
  on 2026-12-05; that part is already applied and verified, before this Change.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The Change corrects a record and adds a defect entry; no product behavior or obligation
changes, so `skip_specs: true` applies.

## Impact

- `CHANGELOG.md` and one new `defects/` entry.
- No product code, no new check, no specification change. The general rule that a recorded value is
  read from the owner that declares it is a separate Change, and this entry does not anticipate its
  form.
