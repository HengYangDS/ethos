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

# DR-0040: The Gate Keeps the Rows That Have Work, and 0.2.0 Keeps Its Freeze

Purpose: preserve the second over-line reading of DR-0029's slip rule, the criterion the cut uses,
the rows that leave 0.2.0 and where they go, and what 0.2.0 lacks without each — without moving a
date or losing a row's intent.

See also: [DR-0029: The Release Candidate Gate Gains the Law, and Its Dates Become Earliest
Dates](dr-0029-release-candidate-gate-successor.md), whose slip rule and dates this record succeeds,
[DR-0035: Release candidate gate scope](dr-0035-release-candidate-gate-scope.md), whose waiver form
this record follows, and [DR-0026: The 0.2.0 Release Candidate Gate Is Recorded With Three
Waivers](dr-0026-release-candidate-gate.md), whose requirement text each row is named against.

## Context

`weekly-page/rows.py` at `dev` = `ea854f979` on 2026-12-07 16:44 read 23 rows left of 43, and 22 in
the gate of 42 with only `residue-class` counted out. The 12-05 page records that
`status-names-the-way-in` left the gate that day, which makes 21 of 41; `rows.py`'s `LEFT` table
does not carry that removal, so the tool reads one higher. Either reading is 6 to 7 over the line of
15 that the 12-05 slip set for the 12-12 release.

The four tag-day readings are 24 against 33 on 11-21, 24 against 24 on 11-28, 22 against 15 on
12-05, and this day's. The 12-05 reading was the first day over its line, and its three consequences
were taken: one row left, the freeze moved from 12-19 to 12-26, and each later line moved one tag
day. `beta.14` took the 12-12 release on 12-07, so this is the second such day, which DR-0029
answers with a scope cut by a successor record and no third date.

`plan-20261120/rows-facts.md` records, row by row, the part any record states, the size measured on
its patch, and the prepared work. Ten of the 21 rows in the gate have no Change, no study and no
stated size. Four have a Change within four tasks of done, three have a landed first slice with its
remainder named, one is drafted, and three have remainders that are documentation of requirement
text that DR-0026 already states.

## Decision

- **The criterion.** A row stays in the 0.2.0 gate when it has a Change with tasks, or a landed
  first slice with its remainder named, or a remainder that is documentation of DR-0026's stated
  text. Every other row needs a design, an implementation, a task list and a proof that do not
  exist, and 19 days remain to the frozen beta in which this repository has landed 0 and 1 whole
  rows a week.
- **Eleven rows stay.** `fast-tier`, `store-retention`, `proof-output-scratch`, `gate-environment`,
  `rehearsal-admission`, `rollback-after-repair`, `lane-operations` and `gate-reuse` on the first
  ground; `stable-release-path`, `release-time-budget` and `first-hour-document` on the third.
- **Ten rows leave the 0.2.0 gate for 0.3.0**, in this order: `release-provenance`, `run-handles`,
  `public-normal-path`, `reference-workstation`, `secret-scan-supply`, `evidence-ref-scan-scope`,
  `build-audit-offline`, `http-retirement`, `test-fault-diagnoses`, `golden-path-journey`.
  Each keeps its stated part, its batch and its place in the plan. Each returns when its Change has
  a converged design and a size measured at a cut, by DR-0029's entry rule. 0.3.0's first batch is
  these ten.
- **What 0.2.0 lacks without them.** The attested release-provenance form; the declared proof
  handle; the public normal path row; the declared reference workstation; the secret scan resolved
  through locked supply; the narrowed evidence-ref scan; the offline build audit; the http
  retirement; the two fault diagnoses; the executor-driven golden-path journey. The date, asset
  digests and signed commits are still published and read back at each tag, proofs still run under a
  host ticket with the kit's record, the gate still reports whether the secret scan is armed, and
  each release still runs the adopter journey on installed bytes.
- **The 12-05 line is written.** `status-names-the-way-in` left the gate on 2026-12-05, as the
  weekly page announced; this record is its first line in a record, which DR-0029 makes a condition
  of any row's leaving. `residue-class` stays as DR-0035 waived it on 12-03.
- **No date moves.** The freeze stays 2026-12-26, the candidate 2026-12-26 at the earliest and the
  stable release 2027-01-02 at the earliest as DR-0029 states them, and no fourth date is written. A
  kept row that misses the freeze leaves by waiver then, and the release entry names it.

## Alternatives Rejected

- **Cut only the six the slip order allows and keep fifteen.** Fifteen rows in nineteen days against
  a measured 0 and 1 a week buys one reading and not the outcome, and the next reading asks again.
- **Cut sixteen and keep only what has a Change.** It drops three landed first slices and three
  documentation rows that cost days rather than weeks.
- **Write a third date.** DR-0029 forbids it because an earlier date had already failed; it moves
  the date backward while the owner's standing direction is to pull dates forward, and it still
  would not be met by the rows.

## Consequences and Boundary

The gate keeps eleven rows whose acceptance is stated above. The ten that leave are not deleted and
their intent is not rewritten: their Changes, designs, plan entries and the owner's words stay where
they are, and the weekly page names each as left for 0.3.0 rather than done. `rows.py`'s `LEFT`
table carries `status-names-the-way-in` so that a reading of the gate agrees with the page.

This record does not change a row's intent, delete a Change, move a date, or release a row from the
plan.

## Evidence and Revisit

Readings: `build/runtime/work/weekly-page/rows-20261207-1644.out` and `rows-20261205-0929.out`; the
page `page-zh-20261205.md` for the first slip and its three consequences;
`plan-20261120/rows-facts.md` for each row's stated part and size; `openspec list` and each Change's
`tasks.md` for the eleven that stay.

Revisit at the 2026-12-26 freeze reading: if a kept row is not done, it leaves by waiver and the
entry names it. Revisit the ten when 0.3.0's first cut measures their patches.
