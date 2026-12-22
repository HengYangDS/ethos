---
subject: ethos:decision:gate-keeps-the-rows-under-work
role: decision
state: canonical
decision_id: DR-0048
decision_status: accepted
date: 2026-12-18
relations:
  current_owner: ../../openspec/specs/distribution/spec.md
  updates: DR-0029
  updated_by:
    - DR-0052
    - DR-0053
---

# DR-0048: The Gate Keeps the Two Rows Under Work, and 0.2.0 Keeps Its Freeze

Purpose: preserve the cut of the 0.2.0 gate made on 2026-12-18 by the owner's decision: the reading
that forces it, the ground on which each of the gate's ten rows stands, the eight rows that leave
for 0.2.1 and what 0.2.0 lacks without them, the protection the cut faces, and the boundary —
without moving a date or changing DR-0029's rules.

See also: [DR-0029: The Release Candidate Gate Gains the Law, and Its Dates Become Earliest
Dates](dr-0029-release-candidate-gate-successor.md), whose slip rule, slip order, protection and
lines this record succeeds, and [DR-0040: The Gate Keeps the Rows That Have Work, and 0.2.0
Keeps Its Freeze](dr-0040-scope-cut-to-rows-with-work.md), whose grounds and form this record
follows and whose boundary it crosses by the owner's recorded decision.

## Context

`weekly-page/rows.py` at `dev` = `f60902482` on 2026-12-18 00:51 read 22 rows left of 43, and 10
in the gate of 31 with the twelve rows of DR-0035 and DR-0040 counted out; the reading is saved as
`weekly-page/rows-20261218-0051.out`. The line of 2026-12-19 is at most 6 in the gate and the line
of 2026-12-26 at most 0: the reading is 4 over the first and 10 over the second.

**The gate's ten.** Two rows have an active Change with tasks: `store-retention` at 17 of 18 and
`proof-output-scratch` at 14 of 18. The other eight have no claimant and no Change with tasks:

- `fast-tier`, `gate-environment`, `rollback-after-repair` and `gate-reuse` have landed first
  slices. `fast-tier`'s remainder is a command that runs the selection under a host ticket;
  `gate-environment`'s is the cache root, whose Change `package-cache-root` is a proposal only;
  `rollback-after-repair`'s is a pinned tree's rollback writing its receipt; `gate-reuse`'s is the
  arming of gates whose key is closed, whose Change `gate-reuse-arming` does not exist.
- `lane-operations` has a drafted Change with a proposal only and no tasks.
- `release-provenance`, `reference-workstation` and `stable-release-path` have no Change.

Since DR-0040's cut on 2026-12-07 one row in the gate has landed: `rehearsal-admission`, whose
Change was archived on 2026-12-13; the gate then read 11 and now reads 10.

**The day.** On 2026-12-19 the gate reads over its line of 6 unless at least four rows land or
leave that day. The slip order's steps name `gate-reuse` only, and none of the other seven. On
2026-12-17 23:07 the release lead put the choice to the owner: leave the rows and take the 12-19
slip, or make one cut on 12-18. The owner answered on 2026-12-18 00:06:12 with 「按照推荐的方式」,
choosing the cut (owner words D-178).

**The protection.** DR-0029's sentence reads: "The rows that state a rule's state or a tracked
pin, the three dependency chains, the fast tier, the release rows of R8 and the reference
workstation do not leave by this order." DR-0040 read it as a boundary its own cut would not
cross, and named `release-provenance` as a release row of R8 and `reference-workstation` on the
protection. It placed `fast-tier` on the landed-first-slice ground without deciding whether the
sentence's "the fast tier" also covers that row. The cut of 2026-12-18 moves all three.

## Decision

- **What binds the cut.** The owner's decision of 2026-12-18 00:06:12, recorded as owner words
  D-178, answering the release lead's report of 2026-12-17 23:07. DR-0029 makes a scope cut a
  successor record and forbids a third date; this is one, and it writes no date. It is not a step
  of the slip order, and it does not change DR-0029's slip rule, slip order, protection list or
  lines, or DR-0035's waivers.
- **The ground to stay.** A row stays when it is under work: a Change with tasks. This is DR-0040's
  first ground, narrowed to the row that has a claimant. The other grounds DR-0040 applied — a
  landed first slice, the protection, documentation of DR-0026's text — held rows that no session
  was working on; they leave here with the ground each one had.
- **Two rows stay.** `store-retention` at 17 of 18 and `proof-output-scratch` at 14 of 18, each an
  active Change with tasks.
- **Eight rows leave the 0.2.0 gate for 0.2.1.**
  - `fast-tier`: a landed first slice of 2026-11-20, and DR-0029's sentence naming "the fast
    tier". 0.2.0 then lacks a command that runs the selection under a host ticket.
  - `gate-environment`: a landed first slice of 2026-11-20, and for its remainder the Change
    `package-cache-root`, a proposal only. 0.2.0 then lacks the cache root.
  - `rollback-after-repair`: a landed first slice of 2026-11-28. 0.2.0 then lacks a pinned
    tree's rollback writing its receipt.
  - `gate-reuse`: a landed first slice of 2026-12-13, and no Change for the arming its remainder
    names. 0.2.0 then lacks the arming of gates whose key is closed and that start no child but
    Git.
  - `lane-operations`: a drafted Change, a proposal only. 0.2.0 then lacks the row, which carries
    the holder ref in lane continuations moved to it from `environment-entry`.
  - `release-provenance`: a release row of R8, unread, with no Change and no study. 0.2.0 then
    lacks the row whole, which names the tag, verifies the installation by source and signer,
    attests the checksum file, keeps releases immutable and runs the release job in a protected
    environment.
  - `reference-workstation`: DR-0029's protection, with no Change and no stated part. 0.2.0 then
    lacks the row itself.
  - `stable-release-path`: documentation of R4's text, with no Change. 0.2.0 then lacks the row
    itself: a complete, rehearsed path for the stable release and its measured time budget.
- **The protection is named, not silently crossed.** DR-0040 kept `release-provenance` and
  `reference-workstation` on DR-0029's protection and declined to cut them, and no step of the
  slip order reaches any of the eight. This record moves the three the protection sentence can be
  read to cover — `fast-tier`, `release-provenance` and `reference-workstation` — by the owner's
  decision of 2026-12-18 alone, not by the slip order. DR-0029's protection list stays as written
  for every later cut. 0.2.0 lacks release provenance of R8's kind and the reference workstation
  by the owner's decision as well as by the cut.
- **The freeze stays at 2026-12-26; no date is written.** DR-0029 derives the candidate and the
  stable day from the freeze by its own conditions, and a day restated here without that
  derivation would be the fiction the rule exists against. (Added to by
  [DR-0052](dr-0052-beta-18-tag-day.md).)
- **Each row that leaves keeps its place.** Its stated part, its batch, its plan entry and the
  owner's words stay as they are. 0.2.1's first batch is these eight in this order, and each
  returns when its Change has a converged design and a size measured at a cut, by DR-0029's entry
  rule.

## Alternatives Rejected

- **Leave the eight and take the 12-19 slip.** The slip order's steps name `gate-reuse` among the
  eight and none of the other seven; those are the rows that no order holds, which DR-0029's
  revisit leaves to the owner's ruling. Waiting would make the 12-26 freeze a reading the gate
  cannot meet — the fault the rule exists to prevent — and the owner chose the cut on 12-18.
- **Keep the three protected rows and cut only the five others.** It leaves five rows against a
  freeze line of 0 in eight days: two active Changes and three rows with no claimant and no
  Change with tasks. The cut would fail at the purpose the owner chose it for.
- **Write a third date.** DR-0029 forbids it, and no date moves here.

## Consequences and Boundary

The gate keeps two rows. The eight that leave are not deleted: their stated parts, Changes,
designs, plan entries and the owner's words stay where they are, and the weekly page will name
each as left for 0.2.1 rather than done. After this record lands, `rows.py`'s `LEFT` table gains
the eight, and the gate reads 23 rows with 2 left: 4 inside the 12-19 line of 6, and 2 over the
12-26 line of 0 until the two kept rows land.

If a kept row is not done at the 2026-12-26 freeze reading, DR-0040's revisit applies: it leaves
by waiver and the release entry names it, as `residue-class` did.

(Applied to 0.2.0 by [DR-0053](dr-0053-0-2-0-stable-release.md): both kept rows left
0.2.0 by waiver and the 0.2.0 entry names them.)

This record does not change a row's intent, delete a Change, move a date, or change DR-0029's
slip rule, slip order, protection list or lines.

## Evidence and Revisit

Readings: `build/runtime/work/weekly-page/rows-20261218-0051.out` for the 12-18 gate reading;
`rows-20261207-1644.out` and DR-0040 for the 12-07 cut and its grounds;
`plan-20261120/rows-facts.md` for each row's stated part and study; the official Change inventory
and each Change's task list for the two Changes with tasks and the two proposals; owner words D-178
and the release lead's report of 2026-12-17 23:07 that it answered.

Revisit at the 2026-12-26 freeze reading: a kept row that is not done then leaves by waiver and
the release entry names it. Revisit the eight when 0.2.1's first cut measures their patches.
