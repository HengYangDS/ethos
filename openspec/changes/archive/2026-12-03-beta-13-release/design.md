# Design

## Context

See the [proposal](proposal.md). DR-0029 sets the tag of 0.2.0-beta.13 for 2026-12-05. A release is
cut from accepted source by the release guide: a release Change moves the version and curates the
entry, lands, and the tag is created at that accepted head after both Forges qualify it. This is the
second release cut this way; the decisions of the archived `beta-12-release` hold unless one below
says otherwise.

## Goals / Non-Goals

Goals:

- One release Change that moves the version, completes the release entry, records what the release
  upgrades from and fills the release's fields in the known-defect entries.
- The reader's pass on the release head before the tag, or each tree it could not read named with
  its reason.

Non-Goals:

- Any gate row and any product code. Rows prepared for 0.2.0-beta.14 land after the tag.
- The task states of active Changes whose parts landed. Each Change records its own when its next
  lane opens; the entry states only what shipped.
- The header form of the known-defect entries. Its conversion is placed after this tag.

## Decisions

1. **The release head is the last landing before the tag.** As in `beta-12-release`: the copies
   run stands for one head, so nothing but this lane lands on `dev` before the tag. Work in lanes
   and proposal refs continues.
2. **The entry is completed from two readings made by readers other than its authors.**
   - **Rests on:** the census of 2026-12-03, which held the fourteen archived Changes, the four
     active Changes with landed parts and the ten changed policy and resource files against
     `[Unreleased]`; and the second reader's pass of the same day over the open drafts' measured
     defects.
   - **Considered:** writing the entry from the lane logs alone, which is how the previous
     entry missed a shipped section of the Docs Registry and two policy files until its review.
   - **Chosen because:** each reading names what a user can observe and the entry does not state.
     A finding is written into the entry when the shipped tree shows it; a finding marked
     uncertain is decided in the lane's review, with its reason recorded in the tasks.
   - **Applies to:** the entry, and one line of the previous entry: a change made after the
     previous tag stands in that release's section, and moves to this entry.
3. **A measured defect becomes an entry only after it is read again on `dev`.**
   - **Rests on:** the second reader's nine findings were measured on dates from 2026-11-15 to
     2026-11-19, and only one was met again on 2026-12-03; two may be stated by existing entries.
   - **Considered:** writing all nine from the drafts' text, which would state defects that a
     later landing may have repaired.
   - **Chosen because:** an entry claims that the released product has the defect. Each finding
     is read against `dev` and the existing entries; one that still stands gets an entry with the
     earliest released tag that has it as its `since`, and one that does not is struck with the
     reading that showed it.
   - **Applies to:** new files under `defects/`. No existing entry changes beyond decision 4.
4. **The release's fields in `defects/` name a tag that this Change does not create.** As in
   `beta-12-release`, decision 3: the four closed entries gain `fixed_in = "v0.2.0-beta.13"`. If
   the tag is not created at this lane's landed head, the release returns to a lane, which
   corrects them.
5. **The reader reads the release head by its rule for a landing without product code.** As in
   `beta-12-release`, decisions 4 and 5: a preview of every readable tree's copy at the release
   head, a full proof under its own ticket where a preview differs in a gate, a gap or a plan step,
   and no tag while a copy shows a new required gap or a new refusal. The entry prints the result
   of the copies run on the candidate that holds this release's last product change.
6. **The release upgrades from 0.2.0-beta.12, and the binding records it.** The record is written
   from the answer of `ethos lane upgrade-from` after the commit that moves `VERSION`, and the
   command is run again until it passes; the test of ETHOS's own binding fails without it.

## Risks / Trade-offs

- [Risk] The copies run is not finished before the tag day. → No tag; the owner hears it that day,
  and the release keeps its head.
- [Risk] A new advisory blocks the release proof between the landing and the tag. → The release
  waits for its repair; the owner hears it that day.
- [Trade-off] Active Changes keep unticked tasks for parts that shipped. → Their next lane records
  them; the entry states the shipped behaviour now.
