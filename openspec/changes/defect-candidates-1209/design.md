# Design

## Context

An entry under `defects/` has the four fields `title`, `state`, `since` and `workaround` in YAML
front matter above a Markdown body (archived Change `defect-entry-headers`), and a repaired defect
does not stay (`resolved-defects-leave`). The candidates come from the maintainers' list of reports
noted since 2026-11-27. See proposal.md - Why.

## Goals / Non-Goals

**Goals:**

- Every defect reported since 2026-11-27 that still holds in the source has an entry.
- Each entry states what was read and what was not, so a reader can tell a measured fact from an
  inference.

**Non-Goals:**

- Reproducing a defect by running ETHOS; the entries rest on reading the source and Git history.
- Repairing any defect, or editing an existing entry's text.

## Decisions

**Which candidates enter.** Three readers read the list against `dev` 1b38ef741 on 2026-12-09, by
source and read-only Git only; the maintainer checked the drafts and added the two the readers did
not reach, and two cold readers then checked every entry against the source. Fifteen still hold and
enter. Five do not: a negative coverage count repaired in 0.2.0-beta.13 and the refused removal of a
specs-root placeholder repaired in 0.2.0-beta.14; two candidates that an existing entry already
covers (`release-branch-left-behind-after-mirror-declared`); and one about a diverged mirror that
the source alone cannot decide.

**`since` is the first tag read that shows the defect.** Where the readers did not read the tags
before it, the body says which tags were read, so the field is a bound the reader can check, not a
claim about every older release.

**Inferred workarounds say so.** A workaround read from the source and not run carries the words
"not run" or "inferred", or says that none is known. Where the report says who made it and when, the
body names the reporter by role, without naming a session, and the date.

**The paradigm comment drops the version.** The comment says the grammar is Keep a Changelog with
bracketed headings; which version the changelog follows is stated once, in `CHANGELOG.md` itself.
No code reads the comment and no digest pins the file.
Alternative: name 2.0.0, the version `CHANGELOG.md` follows; rejected, since a second copy of the
version drifts from the first.

## Risks / Trade-offs

- [An entry states a mechanism that a run would contradict] → Each body names what was not run;
  a maintainer who meets the defect corrects or deletes the entry in its own Change.
- [A lane cut before this Change adds an entry with the same name] → None of the fifteen names
  exists on `dev` or in an open ref on 2026-12-09.
