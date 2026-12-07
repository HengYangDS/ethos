# Design

## Context

`weekly-page/rows.py` at `dev` = `ea854f979`, 2026-12-07 16:44, saved as
`weekly-page/rows-20261207-1644.out`: 23 rows left of 43; 22 in the gate of 42 with only
`residue-class` counted out. The 12-05 page records that `status-names-the-way-in` left the gate
that day, which makes 21 of 41; `rows.py`'s `LEFT` table does not carry that removal, so the tool
reads one higher. Both readings are 6 to 7 over the line of 15 that the 12-05 slip set.

The tag-day readings: 11-21 was 24 against 33; 11-28 was 24 against 24, exactly on its line; 12-05
was 22 against 15, the first day over; 12-07 is the second, and DR-0029 binds the second such day to
a cut by a successor record while forbidding a third date.

Each row's stated part, size and prepared work are read from `plan-20261120/rows-facts.md`, which
records for each row whether any record states a part for it. Ten of the 21 have no Change, no study
and no stated size.

## Goals / Non-Goals

**Goals.**

- Leave 0.2.0 a gate whose rows can all be done before the frozen beta of 2026-12-26.
- Keep every row's intent, batch and place in the plan, and name where each row that leaves goes.
- Write the 12-05 removal into a record, as DR-0029 requires of any row that leaves.
- Write no fourth date.

**Non-Goals.**

- Changing a row's intent, deleting a Change, or releasing a row from the plan.
- Moving a date, including the freeze and the candidate.
- Deciding the order of 0.3.0's batches beyond naming the ten rows as its first batch.

## Decisions

**The criterion.** A row stays in the 0.2.0 gate when it has a Change with tasks, or a landed first
slice with its remainder named, or a remainder that is documentation of what DR-0026's requirement
text already states. Every other row needs a design, an implementation, a task list and a proof that
do not exist yet, and 19 days remain in which this repository has landed 0 and 1 whole rows a week.

**The eleven that stay.**

| Row                     | Why it stays                               | What done means                                         |
| ----------------------- | ------------------------------------------ | ------------------------------------------------------- |
| `fast-tier`             | first slice landed; one command remains    | the selection runs under a host ticket                  |
| `store-retention`       | Change 17/18                               | the last task lands under a proof                       |
| `proof-output-scratch`  | Change 14/18                               | the registry's move lands                               |
| `gate-environment`      | first slice landed; the cache root remains | the cache root is declared and read                     |
| `rehearsal-admission`   | Change 13/14                               | task 5.3 closes on a tag probe that carries a rehearsal |
| `rollback-after-repair` | first slice landed; one receipt remains    | a pinned tree's rollback writes its receipt             |
| `lane-operations`       | drafted Change                             | its design converges and the patch is measured at a cut |
| `gate-reuse`            | Change 22/23                               | the last task lands under a proof                       |
| `stable-release-path`   | documentation of R4's stated text          | the path is declared from the beta.14 chain             |
| `release-time-budget`   | documentation of R4's stated text          | the release day's measured time is stated               |
| `first-hour-document`   | documentation of R10's stated text         | both entry documents carry the install line             |

**The ten that leave, and what 0.2.0 lacks without each.** Each keeps its stated part, its batch and
its place in the plan; it leaves the gate, not the product. The destination is 0.3.0, whose first
batch is these ten in this order, each returning when its Change has a converged design and a size
measured at a cut, by DR-0029's entry rule.

| Row                       | Requirement it serves (DR-0026)                                  | State on 2026-12-07                | What 0.2.0 lacks                                                                            |
| ------------------------- | ---------------------------------------------------------------- | ---------------------------------- | ------------------------------------------------------------------------------------------- |
| `release-provenance`      | R8: provenance names the tag and installation verifies it        | the whole row; no study            | the attested form; tag, assets and signed commits are published and read back               |
| `run-handles`             | R1: a detached proof with a handle                               | no study, no size                  | the declared handle; proofs run under a host ticket with the kit's record                   |
| `public-normal-path`      | not named in the resolution's rows                               | open, no study                     | the row itself                                                                              |
| `reference-workstation`   | R5: the workstation is declared by hardware class                | not named in the resolution's rows | the declaration; the 900-second text stays amended only by a measured figure                |
| `secret-scan-supply`      | R8: the secret scan resolves through locked supply               | not named in the resolution's rows | the resolution through locked supply; the gate reports whether it is armed                  |
| `evidence-ref-scan-scope` | R9: an adopter's local checks stop reading ETHOS's evidence refs | not named in the resolution's rows | the narrowed scan                                                                           |
| `build-audit-offline`     | R11: the build stops waiting on the networked lookup             | not named in the resolution's rows | the offline build audit                                                                     |
| `http-retirement`         | not named in the resolution's rows                               | open, no study                     | the retirement                                                                              |
| `test-fault-diagnoses`    | R11: two recorded faults are diagnosed                           | not named in the resolution's rows | the two diagnoses                                                                           |
| `golden-path-journey`     | R1: a hosted golden-path journey on installed bytes              | not named in the resolution's rows | the executor-driven journey; each release still runs the adopter journey on installed bytes |

**The 12-05 line.** The removal of `status-names-the-way-in` is written into the cut record as its
first line. The weekly page announced it and no record has held it, and DR-0029 makes that a
condition of any row's leaving. `residue-class` is untouched: DR-0035 waived it on 12-03 and its row
states that.

**Alternatives rejected.** Cutting only the six the slip order allows leaves fifteen rows for
nineteen days against a measured 0 and 1 a week: one reading bought and no outcome. Cutting sixteen
drops three landed first slices and three documentation rows that cost days rather than weeks. A
third date breaks the rule whose purpose is that dates stop being fiction, and it moves the date
backward while the owner's standing direction is to pull dates forward.

## Risks / Trade-offs

**The eleven may still miss 12-26.** Then each unfinished row leaves by waiver at the freeze and the
release entry names it; no fourth date is written. This is the same mechanism as `residue-class`,
and it is the reason the record names what 0.2.0 lacks for each row that leaves now.

**0.2.0 ships smaller.** It keeps the operation surface, proof throughput, retention, the gate
environment, rehearsal admission, rollback and gate reuse, and lacks the ten rows' parts above. The
trade is a smaller release whose date holds against a larger one whose date does not.

**0.3.0 inherits an oversized first batch.** Ten rows enter it at once; the batch is sized at its
cut by DR-0029's entry rule, and a row without a converged design moves one batch that day.

**The documentation rows could grow.** If the install line is missing from an entry document,
`first-hour-document` becomes writing as well as stating. That is still days, not weeks, and it is
the precondition the slip order already names for it.
