# Proposal

## Why

Each of the 79 entries under `defects/` opens with a `+++` TOML header whose `title` and
`workaround` sit on one line each, and the longest such line runs to 388 columns. The owner found
these long header lines hard to read and chose, on 2026-11-28, YAML front matter with long values
folded. Five defects read in the source since 2026-11-27 also have no entry yet.

## What Changes

- Every entry's header becomes YAML front matter between `---` fences: `title`, `state`, `since`
  and `workaround` in that order, then `tickets` where an entry has it, as a mapping. Each text
  value is double-quoted on one line, or, when that line would pass 100 columns, a folded block
  scalar. The fields, their values and every body stay as they are.
- Five entries are added, each read against `dev` on 2026-12-09:
  `archived-change-edit-not-refused`, `artifact-retention-stated-twice`,
  `forge-protection-not-read`, `report-reader-opens-any-tracked-file` and
  `yaml-read-without-a-length-bound`.

Not breaking: no command, gate, test or shipped file reads `defects/`.

Out of scope: a command that reads the entries and a check of their form, which stay a later Change
whose text the owner sees before its lane opens; any change to the fields or to how an entry is
found, written or closed.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement changes, so the Change sets `skip_specs`.

## Impact

- `defects/`: five entries added, then 84 headers rewritten (the 79 kept and the five added).
- `CHANGELOG.md`: one line under Changed.
