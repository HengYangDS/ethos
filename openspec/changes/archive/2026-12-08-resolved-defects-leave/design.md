# Design

## Context

The form and the writers of an entry under `defects/` were set by the archived Change
`known-defect-entries`: five fields (`title`, `state`, `since`, `fixed_in`, `workaround`); the lane
that repairs a defect sets `state = "closed"`; the change that writes a release's entry fills
`fixed_in` for the entries closed since the previous tag. Nothing deletes an entry, so repaired
entries accumulate. See proposal.md - Why for the count and the owner's request.

## Goals / Non-Goals

**Goals:**

- The directory holds only defects that a released or unreleased version of ETHOS still has.
- Each field of the form carries a value in some kept entry.

**Non-Goals:**

- A command or gate that reads the directory.
- Changing how an entry is found, written or closed.

## Decisions

**The release that ships a repair deletes the entry.** The changelog entry of a release already
names each entry that it closes, and Git history keeps the file, so the deleted entry's facts stay
reachable from the release that ended it. Keeping the file with `fixed_in` set would answer the same
question from a second place. The alternative of moving repaired entries under a subdirectory keeps
the files, which the owner asked to remove, and the reading rules refuse any file below the
directory.

**`fixed_in` leaves the form.** A kept entry is open (`fixed_in` empty by rule) or closed on `dev`
and in no release (empty until the release, which now deletes it), so the field holds nothing in any
kept entry. The remaining reading rules are those of `known-defect-entries` without the field and
without the rule that refuses `fixed_in` on an open entry.

**Closed and unreleased entries stay.** An adopter on the latest release still has the defect, and
the entry's workaround still applies to that adopter, until the release that ships the repair.

**Which entries count as repaired.** An entry leaves when `state = "closed"` and its `fixed_in`
names a tag whose history holds the commit that closed it; all 16 such entries passed that reading
on 2026-12-08. The one closed entry with an empty `fixed_in` stays.

## Risks / Trade-offs

- [A reader looks for a repaired defect in `defects/` and does not find it] → the release's
  changelog entry names it, and `git log --diff-filter=D -- defects/` lists every deleted entry.
- [A release lead keeps filling `fixed_in` from habit] → the release step list that the release
  Change names as a task states the deletion.
