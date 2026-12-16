# Proposal: release head of 0.2.0-beta.16

## Why

The owner chose on 2026-12-16 to send D-168's empty-address repair early, in a release of its own
rather than in the frozen beta (owner-words D-169 「2 提前单独发」, relayed by `local_1fe0882b`);
the frozen beta of 2026-12-26 takes the next name, `0.2.0-beta.17`, on its unchanged day and freeze
rule. `dev` still carries the version of 0.2.0-beta.15, and an accepted requirement binds a release
tag to the `VERSION` of its tree, so the release needs its own Change before it can be tagged. The
release is cut from accepted dev `d4adff34a`, where D-168's repair landed on 2026-12-16, and states
every other change dev holds since the tag, as design decision 1 says.

## What Changes

- `VERSION` moves to `0.2.0-beta.16`.
- `[Unreleased]` becomes the `0.2.0-beta.16` entry, completed from the census of the Changes
  archived since the previous tag and of the shipped policy files: every observable change gets its
  line and every flagged line is corrected or removed.
- The repair D-168 ships here: `lane repair-signature --corrections` accepts an empty recorded
  `expected.email` while still refusing an empty `replacement`, and a new tag never writes the
  `Name <>` line Git produces for an empty address — its tagger is read once, through the same
  effective identity, and a missing address is refused with
  `release_tag_tagger_identity_unavailable`.
- `.ethos/release.toml` records `[release.upgrade_from]` as `ethos lane upgrade-from` derives it
  after the commit that moves `VERSION`.
- Under `defects/`, every entry whose repair ships in this release is deleted and named in the
  entry; the entries still open keep their `since`.
- `docs/decisions/dr-0045-copies-run-waiver-dmgr.md` records the owner's waiver of the one new
  required gap the copies run found before the tag, under DR-0029.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. A release entry changes no requirement, so `.openspec.yaml` sets `skip_specs: true`.

## Impact

`VERSION`, `CHANGELOG.md`, `.ethos/release.toml`, `defects/` and `docs/decisions/`. No gate row
and no requirement.

Out of scope: the lanes still open when the release is cut. `20261216-docs-paradigm-terminal`
touches `CHANGELOG.md`; if it lands after the release head and before the tag, the entry is read
again against the diff from the release head to the tag's head, as step 11 of the beta.15 list
requires. `work/20261216-interpreter-source-refusal` waits on the owner's decision between its two
landing forms and is not part of this release.
