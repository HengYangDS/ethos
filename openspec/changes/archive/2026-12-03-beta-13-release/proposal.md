# Proposal

## Why

DR-0029 sets the tag of 0.2.0-beta.13 for 2026-12-05. A release's execution plan is the plan's rows;
this Change keeps the release's own steps, so that none waits in an archived follow-up.

- `dev` still holds the version of the previous release. An accepted requirement binds a release
  tag to the `VERSION` of its tree, so the tag needs a tree whose version is 0.2.0-beta.13.
- Fourteen Changes were archived on `dev` since the previous tag, and four active Changes have
  landed parts. The `[Unreleased]` entry was written lane by lane. A reader held every one of them,
  and the ten shipped policy and resource files that changed, against it on 2026-12-03: six user
  observable changes are missing or stand in the wrong section, and five more are uncertain.
- A second reader held the measured defects that the open drafts state against `defects/` and
  `[Unreleased]` on 2026-12-03: nine stand in neither, and one repair that landed is not stated.
- Four entries under `defects/` are closed with an empty `fixed_in`; no entry has an empty `since`.
- Of the nine gate rows of this batch, one is archived and one left 0.2.0 by DR-0035's waiver on
  2026-12-03. The entry states the rows by state as the weekly page reads them.
- The release binding records each release that the release upgrades from; this release upgrades
  from 0.2.0-beta.12.
- The copies run is read by a session other than the batch's authors' on the release head before
  the tag.

## What Changes

- `VERSION` moves to `0.2.0-beta.13`.
- The `[Unreleased]` entry becomes the `0.2.0-beta.13` entry, completed from the census and the
  lane's review. It names the release that it upgrades from, the law by state, the result of the
  copies run, and where the known open defects are kept with their count at the release head. The
  line that the previous entry holds for a change made after its tag moves to this entry.
- `.ethos/release.toml` records under `[release.upgrade_from]` the releases that
  `ethos lane upgrade-from` derives for 0.2.0-beta.13.
- Under `defects/`, the four closed entries gain `fixed_in = "v0.2.0-beta.13"`. Each of the second
  reader's nine findings that still stands on `dev` becomes an entry, with the earliest released tag
  that has it as its `since`. No open entry is edited otherwise.
- After the landing, by the release guide: the reader's pass on the release head, the qualification
  of the release head on both Forges, the tag, the build and the journey. The tasks' follow-up
  section lists them.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `skip_specs: true` applies.

## Impact

`VERSION`, `CHANGELOG.md`, the release binding and files under `defects/`. No row lands in this
Change, and no product code changes.
