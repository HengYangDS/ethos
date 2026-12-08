# Design

## Context

The form of an entry under `defects/` was set by the archived Change `known-defect-entries` and
narrowed by `resolved-defects-leave` to four fields (`title`, `state`, `since`, `workaround`) and an
optional `tickets` table, in a `+++` TOML header above a Markdown body. Nothing in the product reads
the directory; the entries are read by people and by the maintainers' own scripts. See proposal.md -
Why for what the owner asked.

## Goals / Non-Goals

**Goals:**

- No header line of an entry passes 100 columns, so a header reads without horizontal scrolling.
- Every entry keeps its field values exactly, each text value a string.

**Non-Goals:**

- A reader of the entries in the product, or a check of their form.
- Changing the fields, the states or the reading rules.

## Decisions

**YAML front matter, every value double-quoted.** YAML front matter is the header form Markdown
tools already recognise between `---` fences, and Prettier keeps it as it is. An unquoted YAML
scalar can read as something other than text: `0.2` as a number, a date as a date, `yes` as a
boolean, and an empty value as null. Double quotes, or a folded block, keep each text value a
string, as TOML did; `tickets` stays a mapping.
Alternative: keep TOML and break long values with TOML's multi-line strings; rejected, because a
multi-line basic string keeps line breaks unless each line ends in a backslash, which is harder to
read than the long line.

**A long value is a folded block scalar.** A value whose `key: "value"` line would pass 100 columns
is written as `key: >-` followed by the value indented two spaces and wrapped so that no line,
indent included, passes 100 columns. Folding joins the lines with single spaces and `-` drops the
final line break, so the value reads back equal to the one-line string. A value the script does not
fold (leading or trailing space, two spaces in a row, a line break) stays double-quoted on one
line.

**Converted by one script, read back before it writes.** Each new header is parsed again and must
equal the old TOML table field for field before its entry is written; an entry that does not is
not written and the run exits 1, which stops the lane before its commit. The body after the header
is copied byte for byte. The five new entries are committed in the old form first, so the
conversion is one commit that changes headers only.

**Which candidates enter.** Seven drafted candidates were read against `dev` 8a60f0c90 on
2026-12-09. Five still hold and enter, with `since` set to the first release whose source shows
the defect. Two were repaired in released tags and do not enter, since `resolved-defects-leave`
deletes a repaired entry.

## Risks / Trade-offs

- [A lane cut before this Change edits an entry] → It meets a conflict when it refreshes; it takes
  `dev`'s converted header, applies its own field changes and keeps its body. On 2026-12-09 no open
  ref outside `dev` edits `defects/`.
- [A script still reads the `+++` form] → No command, gate or test reads the entries; a
  maintainer's own script that reads them has to read YAML front matter from this commit on.
