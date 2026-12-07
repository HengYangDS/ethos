# Design

## Context

`weekly-page/rows.py` at `dev` = `ea854f979`, 2026-12-07 16:44, saved as
`weekly-page/rows-20261207-1644.out`: 23 rows left of 43; 22 in the gate of 42 with only
`residue-class` counted out. The 12-05 page records that `status-names-the-way-in` left the gate
that day, which makes 21 of 41; the tool not carrying that removal is a stated difference, not a
second fact.

The line is 15, not the 6 the tool prints: DR-0035 moves the line read on a slip day and each later
line one tag day, and the 12-05 page states the next tag day's line as 15. The reading is 6 over 15
and 15 over the unshifted 6; either is beyond the four that move the freeze. I read 12-07 as the
12-12 release's tag day because the tool assigns `beta.14` that batch and the owner asked on 12-05
to pull dates forward, and I mark that as a reading: DR-0029's five named days do not include 12-07.

`plan-20261120/rows-facts.md` records each row's part, size and prepared work. No Change and no
stated size hold for the ten that leave; a missing study is stated for `release-provenance` and
`run-handles` only, and the other eight read "not stated".

## Goals / Non-Goals

**Goals.** Leave 0.2.0 a gate whose rows can be finished before the frozen beta of 2026-12-26. Keep
every row's intent, batch and plan entry, and name the route each leaving row takes. Write the 12-05
removal into a record. Write no third date.

**Non-Goals.** Changing a row's intent, deleting a Change, moving a date, or cutting across the slip
order's protected list.

## Decisions

**The grounds to stay.** A Change, drafted or with tasks; a landed first slice with its remainder
named; a place in the slip order's protected list; or, where the order does not name the row,
documentation of DR-0026's text.

| Row                     | Ground                                                             |
| ----------------------- | ------------------------------------------------------------------ |
| `store-retention`       | Change 17/18                                                       |
| `proof-output-scratch`  | Change 14/18                                                       |
| `rehearsal-admission`   | Change 13/14                                                       |
| `gate-reuse`            | Change 22/23; the order's step-4 row that DR-0026 refused to waive |
| `lane-operations`       | a drafted Change, no tasks                                         |
| `fast-tier`             | landed first slice; the order also protects the fast tier          |
| `gate-environment`      | landed first slice, the cache root remaining                       |
| `rollback-after-repair` | landed first slice, one receipt remaining                          |
| `release-provenance`    | a release row of R8, which the order does not let leave            |
| `reference-workstation` | named by the order as not leaving                                  |
| `stable-release-path`   | documentation of R4's text, not named by the order                 |

**The ten that leave, by route.**

| Row                       | Route                | Requirement                 | State                        | What 0.2.0 lacks                                                           |
| ------------------------- | -------------------- | --------------------------- | ---------------------------- | -------------------------------------------------------------------------- |
| `release-time-budget`     | order step 2, waiver | R4                          | no Change, no size           | the declared budget; the 12-07 span is one reading                         |
| `test-fault-diagnoses`    | order step 2, waiver | R11                         | no Change, no size           | the two diagnoses                                                          |
| `first-hour-document`     | order step 3         | R10                         | no Change, no size           | the row's form of the install line                                         |
| `build-audit-offline`     | order step 4, owner  | R11                         | no Change, no size           | the offline build audit                                                    |
| `secret-scan-supply`      | order step 4, owner  | R8                          | no Change, no size           | locked-supply resolution and the unarmed state                             |
| `evidence-ref-scan-scope` | order step 4, owner  | R9                          | no Change, no size           | the narrowed evidence-ref scan                                             |
| `run-handles`             | this record's cut    | R1                          | no Change, no size, no study | the declared proof handle                                                  |
| `public-normal-path`      | this record's cut    | not named in the resolution | no Change, no size           | the row itself                                                             |
| `http-retirement`         | this record's cut    | not named in the resolution | no Change, no size           | the retirement                                                             |
| `golden-path-journey`     | this record's cut    | R1                          | no Change, no size           | the executor-driven journey; the release's journey runs on installed bytes |

The owner's-decision route is DR-0029's own requirement for that step, and the owner gave it on
2026-12-07: "按照你认为最佳的策略推进……你自己拿主意吧".

**Destination.** 0.3.0's first batch is these ten in this order; each returns when its Change has a
converged design and a size measured at a cut, by DR-0029's entry rule.

**Alternatives rejected.** Cutting `reference-workstation` and `release-provenance` crosses the
order's protected list, which this record system exists to prevent. Cutting only the order's six
meets the line and not the freeze: fifteen rows in nineteen days at the measured pace. A third date
breaks the rule and moves the date backward.

## Risks / Trade-offs

**The eleven may still miss 12-26.** Then each unfinished row leaves by waiver at the freeze and the
release entry names it, as `residue-class` did; no third date is written.

**0.2.0 ships smaller.** It keeps the operation surface, proof throughput, retention, the gate
environment, rehearsal admission, rollback and gate reuse, release provenance and the reference
workstation, and lacks the ten rows' parts above.

**0.3.0 inherits ten rows at once.** The batch is sized at its cut; a row without a converged design
moves one batch that day.

**The protected rows stay without a study.** `release-provenance` and `reference-workstation` remain
in the gate because the order protects them, not because their size is known; their patches are
unmeasured, and the freeze reading is where that shows.
