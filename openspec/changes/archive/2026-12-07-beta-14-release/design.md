# Design: release head of 0.2.0-beta.14

## Context

See the [proposal](proposal.md). DR-0029 names 2026-12-12 for the tag of 0.2.0-beta.14, and the
repository's owner asked on 2026-12-05 for the dates to move forward. A release is cut from accepted
source by the release guide: a release Change moves the version and curates the entry, lands, and
the tag is created at that accepted head after both Forges qualify it. This is the third release cut
this way; the decisions of the archived `beta-13-release` hold unless one below says otherwise.

The lane opens on the repaired `dev` at `c391427d7`: `build-isolation-requires` (owner decision
D-79b)
declared four build requirements that the isolated build's hooks import, and the hosted CI on that
`dev` is green on both Forges. Before that repair, GitHub's `uv sync --locked --group dev` stopped
five jobs on the base, which would have failed this release's qualification.

## Goals / Non-Goals

Goals:

- One release Change that moves the version, completes the release entry, records what the release
  upgrades from, declares the product's rehearsal peer and fills the release's fields in the
  known-defect entries.
- An entry whose first lines tell a reader on Python 3.12 or 3.13 that this release ends their
  support, and what they get.
- The reader's pass on the release head before the tag, or each tree it could not read named with
  its reason.

Non-Goals:

- Any gate row and any product code. Rows prepared for the next release land after the tag.
- An observer with a wider interpreter line than ETHOS's own. Extension point: the observer's two
  modules and the requirement that a native attempt passes to the session; a second distribution
  would join there.
- The arming of the rehearsal rule; the draft `release-rehearsal-arming` holds it.
- The header form of the known-defect entries.

## Decisions

1. **The release head is the last landing before the tag, and a later landing re-opens the entry.**
   As in `beta-13-release`, decision 1. The tag of 0.2.0-beta.13 moved past two later landings and
   its entry was not read again, which is what `beta13-release-notes-correction` repairs. If a
   landing follows this lane before the tag, the entry is read against the diff from the release
   head to the tag's head, and the release returns to a lane when that reading finds a line to
   change.
2. **The entry is completed from readings made by a reader other than its authors.** Rests on the
   census of 2026-12-06, which held `[Unreleased]` against the diff from the previous tag to `dev`,
   its shipped policy files and wheel resources included. Considered writing the entry from the lane
   logs alone, as the two previous designs record; chosen because each reading names what a user can
   observe and the entry does not state. A finding is written into the entry when the shipped tree
   shows it; a finding marked uncertain is decided in the lane's review, with its reason recorded in
   the tasks. Applies to the entry.
3. **The end of Python 3.12 and 3.13 is a Removed, marked breaking, and stated from a run.** Rests
   on `requires-python` moving from `>=3.12,<3.15` to `>=3.14,<3.15`, the source's unparenthesized
   `except` list and `annotationlib`, no CI leg below 3.14, and the installer probe of 2026-12-05 in
   which uv refuses the wheel on 3.12.16 and 3.13.18 and resolves it on 3.14.10. Considered keeping
   the line under Changed, where a reader who installs on 3.13 meets it in the middle of a CI
   paragraph; chosen because the changelog's own format puts an ended support under Removed and the
   release guide's marker is what an upgrading reader searches for. Applies to the entry's first
   section.
4. **The observer question is closed, and this release states the decoupling.** Rests on the owner's
   answer of 2026-12-05 12:12 (「选先解耦」, D-76), `observer-decoupling` archived on `dev` at
   `a306b6b74`, and `[Unreleased]`'s Fixed bullet: the observer is a wheel derived from the invoking
   runtime's verified wheel, declaring `Requires-Python: >=3.9`, packed deterministically and stored
   by digest. Considered keeping the earlier draft's second Removed bullet, which said a session on
   3.12 or 3.13 cannot install the observer; it is now false. Applies to Removed (one break, not
   two), Fixed, and `entry-delta-20261206.md`.
5. **The test ceiling's step is stated as the earlier step was.** `test-budget-step-120` moved the
   ceiling of Python tests in the shipped format-selection policy from 115,000 to 120,000
   line-equivalents and wrote no line. The 0.2.0-beta.12 entry stated the step before it among the
   shipped policy files that a governed repository does not observe; this entry does the same.
6. **The correction of the previous entry is carried, not written twice.**
   `beta13-release-notes-correction` is already archived on `dev` (2026-12-05), so this lane carries
   it and writes none of its lines again; a second wording would give the two lanes a conflict in
   every line.
7. **The product declares its rehearsal peer in this lane.** Decisions 4 and 8 of
   `rehearsal-admission`: the table is read only by a runtime that contains that Change, and an older
   runtime reports it as an unknown key of the release binding. This lane is the first whose selected
   runtime reads it. The reading at the tag's probe closes task 5.3 of that Change.
8. **`itertools.batched` gets no line.** It replaces two hand-built loops with the same result; no
   user observes it.
9. **The release's fields in `defects/` name a tag that this Change does not create.** As in
   `beta-13-release`, decision 4.
10. **The reader reads the release head by its rule for a landing without product code.** As in
    `beta-13-release`, decision 5. The entry prints the result of the copies run on the candidate that
    holds this release's last product change.
11. **The release upgrades from 0.2.0-beta.13, and the binding records it.** As in
    `beta-13-release`, decision 6.
12. **A second break: the release tag is derived from `VERSION`.** `release-tag-from-version` is
    archived at `0c26c60d5` and declares itself BREAKING: a release request that names no tag now
    creates the signed tag `v` followed by the committed version where an aligned mirror release used
    to validate without effect, and every release runs the tag and changelog policy, so a repository
    without a declared `v*` pattern or without the version in its changelog can no longer move a
    release ref tagless. Its own commit wrote no `[Unreleased]` line, so this lane writes it.
13. **This lane closes `defects/proposal-ref-refused-for-merged-release-history`.** Agreed with the
    session that landed `published-release-history` (its task 2.2), whose lane would need another
    proof to close it. The lane sets `fixed_in = "v0.2.0-beta.14"` and states the repair in the
    entry, and that session ticks its task when it archives.

## Risks / Trade-offs

- [Risk] A governed repository's session on Python 3.12 or 3.13 fails its native gate under
  0.2.0-beta.13. → This release removes that limit (decision 4); the entry says so under Fixed.
- [Risk] The copies run is not finished before the tag day. → No tag; the owner hears it that day.
- [Risk] A new advisory blocks the release proof between the landing and the tag. → The release
  waits
  for its repair; the owner hears it that day.
- [Trade-off] `rehearsal-admission` stays active with one task open across this release. → The tag's
  probe closes it, and the lane after the tag archives it.

## Open Questions

None.
