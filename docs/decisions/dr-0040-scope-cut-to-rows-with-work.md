---
subject: ethos:decision:scope-cut-to-rows-with-work
role: decision
state: canonical
decision_id: DR-0040
decision_status: accepted
date: 2026-12-07
relations:
  current_owner: ../../openspec/specs/distribution/spec.md
  updates: DR-0029
---

# DR-0040: The Gate Keeps What the Rule Protects and What Has Work

Purpose: preserve the second over-line reading of DR-0029's slip rule, the ground each row stands
on, the route each row that leaves takes, and what 0.2.0 lacks without it — without moving a date,
cutting a row the rule protects, or losing a row's intent.

See also: [DR-0029: The Release Candidate Gate Gains the Law, and Its Dates Become Earliest
Dates](dr-0029-release-candidate-gate-successor.md), whose slip rule, slip order and dates this
record succeeds, [DR-0035: Release candidate gate scope](dr-0035-release-candidate-gate-scope.md),
whose waiver form this record follows, and [DR-0026: The 0.2.0 Release Candidate Gate Is Recorded
With Three Waivers](dr-0026-release-candidate-gate.md), whose requirement text the rows are named
against.

## Context

`weekly-page/rows.py` at `dev` = `ea854f979` on 2026-12-07 16:44 read 23 rows left of 43, and 22 in
the gate of 42 with only `residue-class` counted out; the reading is saved as
`weekly-page/rows-20261207-1644.out`. The 12-05 page records that `status-names-the-way-in` left the
gate that day, which makes 21 of 41. That `rows.py` does not carry the removal, so the tool reads
one higher, is a known and stated difference, not two facts.

**The line.** `rows.py` prints this release's line as 6, because its table predates the 12-05 slip.
DR-0035's rule moves the line read that day and each later line one tag day, and the 12-05 page
states the next tag day's line as 15. The line the 12-12 release is read against is therefore 15,
and the reading is 6 over it; against the unshifted 6 it is 15 over. Either line is exceeded by more
than the four that move the freeze.

**The tag day.** I read 12-07 as the 12-12 release's tag day: `rows.py` assigns `beta.14` that
batch, and the owner asked on 2026-12-05 to pull the dates forward. This is a reading, not a stated
fact; DR-0029's five named tag days do not include 12-07. The three earlier readings are 24 against
33 on 11-21, 24 against 24 on 11-28, and 22 against 15 on 12-05, which was the first day over its
line.

**The rows.** `plan-20261120/rows-facts.md` records each row's stated part, size and prepared work.
No Change and no stated size hold for all ten rows that this record sends away. A missing study is
stated for two of them, `release-provenance` and `run-handles`; the other eight read "not stated",
which is not the same as studied and found absent. Four rows have a Change within four tasks of
done, three have a landed first slice with its remainder named, one is drafted, and three carry
remainders that are documentation of DR-0026's text.

## Decision

- **What binds the cut.** DR-0029 answers the second day over the line with a cut by a successor
  record and no third date. It also states which rows may not leave by the slip order: the rows that
  state a rule's state or a tracked pin, the three dependency chains, the fast tier, the release
  rows of R8, and the reference workstation. This record cuts to that boundary and does not cross
  it.
- **The grounds to stay.** A row stays when it has a Change, drafted or with tasks; or a landed
  first slice with its remainder named; or a place in the slip order's protected list; or, where the
  order does not name it, a remainder that is documentation of DR-0026's text.
- **Eleven rows stay.** On a Change: `store-retention` 17/18, `proof-output-scratch` 14/18,
  `rehearsal-admission` 13/14, `gate-reuse` 22/23, and `lane-operations` as a drafted Change with no
  tasks. On a landed first slice: `fast-tier`, `gate-environment`, `rollback-after-repair`. On the
  order's protection: `release-provenance` as a release row of R8, and `reference-workstation`. On
  documentation that the order does not name: `stable-release-path`.
- **Ten rows leave the 0.2.0 gate for 0.3.0, by four routes.**

  By the slip order's second step, each by a recorded waiver: `release-time-budget` and
  `test-fault-diagnoses`. 0.2.0 then lacks the declared time budget and the two diagnoses; the
  release day of 2026-12-07 measured 13:45 to 14:33, and that figure is one reading held in
  `build/evidence/release/v0.2.0-beta.14-release-journey/`, not the declared budget.

  By the slip order's third step, whose condition is met: `first-hour-document`. 0.2.0 then lacks
  the row's own form of the install line in both entry documents.

  By the owner's decision, which DR-0029 requires for this step and which the owner gave on
  2026-12-07 in the words "按照你认为最佳的策略推进……你自己拿主意吧": `build-audit-offline`, `secret-scan-supply` and
  `evidence-ref-scan-scope`. 0.2.0 then lacks the offline build audit, the secret scan resolved
  through locked supply with its unarmed state stated, and the narrowed evidence-ref scan. Nothing
  stands in for them.

  By this record's own scope cut, these four not being named by the order: `run-handles`,
  `public-normal-path`, `http-retirement`, `golden-path-journey`. 0.2.0 then lacks the declared
  proof handle, the public normal path, the http retirement, and the executor-driven journey on
  installed bytes. For the last, each release still runs the adopter journey on installed bytes —
  2026-12-07's ran three legs and its receipt is promoted beside the release — which is that
  behaviour and not the row's declared form.

- **Each row that leaves keeps its place.** Its stated part, its batch, its plan entry and the
  owner's words stay as they are. 0.3.0's first batch is these ten in this order, and each returns
  when its Change has a converged design and a size measured at a cut, by DR-0029's entry rule.
- **The 12-05 line is written.** `status-names-the-way-in` left the gate on 2026-12-05, as the
  weekly page announced; this record is its first line in a record, which DR-0029 makes a condition
  of any row's leaving. `residue-class` stays as DR-0035 waived it on 12-03.
- **The freeze stays at 2026-12-26**, the day the 12-05 slip moved it to from DR-0029's 12-19. This
  record states no candidate or stable day: DR-0029 derives both from the freeze by its own
  conditions, and a day restated here without that derivation would be the fiction the rule exists
  against. No third date is written.

## Alternatives Rejected

- **Cut `reference-workstation` and `release-provenance` too.** The slip order names both as rows
  that do not leave by it, and a cut that crosses that line is the kind of scope change this record
  system exists to prevent. Their remainders are not documentation either, so they stay on the rule
  rather than on a judgement about their value.
- **Cut only the six the order allows.** It leaves fifteen against a line of 15 and a freeze that
  then needs fifteen rows in nineteen days at the measured pace: the line is met and the freeze is
  not. Four rows the order does not name, with no Change and no stated size, are what makes the
  difference.
- **Write a third date.** DR-0029 forbids it because an earlier date had already failed, and it
  moves the date backward while the owner's standing direction is to pull dates forward.

## Consequences and Boundary

The gate keeps eleven rows. The ten that leave are not deleted: their Changes, designs, plan entries
and the owner's words stay where they are, and the weekly page will name each as left for 0.3.0
rather than done. After this record lands, `rows.py`'s `LEFT` table gains `status-names-the-way-in`
and the ten, and the gate reads 31 rows with 11 left.

This record does not change a row's intent, delete a Change, move a date, cross the slip order's
protected list, or release any row from the plan.

## Evidence and Revisit

Readings: `build/runtime/work/weekly-page/rows-20261207-1644.out` and `rows-20261205-0929.out`; the
page `page-zh-20261205.md` for the first slip, its three consequences and the shifted line;
`plan-20261120/rows-facts.md` for each row's stated part, size and study; the official Change
inventory and each Change's task list for the five rows that stand on a Change; the promoted receipt
`build/evidence/release/v0.2.0-beta.14-release-journey/` for the release day's measured span and the
adopter journey.

The landing-rate figure this record rests on — 0 and 1 whole rows a week — covers the two weeks
before 2026-12-05. It is not the rate of the release's whole life: `beta.11` landed 10 of 10 and
`beta.12` 9 of 9 in their weeks, and the two weeks measured were the ones the release line consumed.

Revisit at the 2026-12-26 freeze reading: a kept row that is not done then leaves by waiver and the
release entry names it, as `residue-class` did. Revisit the ten when 0.3.0's first cut measures
their patches.
