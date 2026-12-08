# Proposal

## Why

`defects/` keeps an entry after its repair ships: the release that carries the repair fills
`fixed_in` and the file stays. On 2026-12-08 the directory held 95 entries, 16 of them repaired in
0.2.0-beta.12, beta.13 or beta.14, so one entry in six described a defect that no supported release
has. The owner asked on 2026-12-08 that fully repaired entries leave the directory instead of taking
its place.

## What Changes

- The 16 entries whose repair shipped in a released tag are deleted. Each one's closing commit was
  read inside the tag that its `fixed_in` names. Git history and the release entries in
  `CHANGELOG.md`, which name the entries each release closes, keep them.
- The release that ships a repair deletes the entry, and its changelog entry names it, instead of
  filling `fixed_in`. An entry whose repair is on `dev` but in no release keeps `state = "closed"`
  until that release.
- `fixed_in` leaves the entry's form, since no kept entry can hold a value in it; the other fields
  and the reading rules stay. The 79 kept entries lose the line.
- The entry `forge-accepted-history-with-foreign-unsigned-commits` names the release that ships its
  repair as the one after 0.2.0-beta.14: it was closed on 2026-11-30 and its repair landed on
  2026-12-08, after beta.14's tag.

Not breaking: no command, gate or shipped file reads `defects/`.

Out of scope: the command that reads `defects/` and the check of its form, which stay later
Changes; ticket numbers under `[tickets]`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, so the Change sets `skip_specs`.

## Impact

- `defects/`: 16 files deleted, 79 files lose `fixed_in`, one sentence corrected.
- `CHANGELOG.md`: one line under Removed.
