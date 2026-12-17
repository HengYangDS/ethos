# Design

## Context

`weekly-page/rows.py` at `dev` = `f60902482`, 2026-12-18 00:51, saved as
`weekly-page/rows-20261218-0051.out`: 22 rows left of 43; 10 in the gate of 31 with the twelve
rows of DR-0035 and DR-0040 counted out. The line of 2026-12-19 is at most 6 in the gate and the
line of 2026-12-26 at most 0: the reading is 4 over the first and 10 over the second.

`plan-20261120/rows-facts.md` records each row's stated part and study. Of the gate's ten, two
have an active Change with tasks and eight do not: `fast-tier` (remainder: a command that runs
the selection under a host ticket), `gate-environment` (the cache root; its Change
`package-cache-root` is a proposal only), `rollback-after-repair` (a pinned tree's rollback
writing its receipt), `gate-reuse` (arming; its Change `gate-reuse-arming` does not exist),
`lane-operations` (a drafted Change, a proposal only), `release-provenance` (a release row of R8,
unread, no Change), `reference-workstation` (no Change), `stable-release-path` (no Change).

DR-0029's slip order names `gate-reuse` among its steps and none of the other seven; its revisit
leaves the rows that no order holds to the owner. The owner decided the cut on 2026-12-18.

## Goals / Non-Goals

**Goals.** Leave 0.2.0 a gate whose rows are under work and can land before the frozen beta of
2026-12-26. Keep every row's intent, batch and plan entry, and name each leaving row's ground and
what 0.2.0 lacks without it. Name the protection the cut faces. Write no date.

**Non-Goals.** Changing a row's intent, deleting a Change, moving a date, or changing DR-0029's
slip rule, slip order, protection list or lines.

## Decisions

**The grounds to stay.** One ground: a Change with tasks — a row under work.

| Row                     | Ground                                                   | Leaves or stays |
| ----------------------- | -------------------------------------------------------- | --------------- |
| `store-retention`       | Change 17/18                                             | stays           |
| `proof-output-scratch`  | Change 14/18                                             | stays           |
| `fast-tier`             | landed first slice; DR-0029's protection sentence        | leaves          |
| `gate-environment`      | landed first slice; `package-cache-root` a proposal only | leaves          |
| `rollback-after-repair` | landed first slice                                       | leaves          |
| `gate-reuse`            | landed first slice; `gate-reuse-arming` does not exist   | leaves          |
| `lane-operations`       | a drafted Change, proposal only                          | leaves          |
| `release-provenance`    | a release row of R8, unread, no Change                   | leaves          |
| `reference-workstation` | DR-0029's protection, no Change                          | leaves          |
| `stable-release-path`   | documentation of R4's text, no Change                    | leaves          |

**The protection.** DR-0040 kept `release-provenance` and `reference-workstation` on DR-0029's
protection and declined to cross it, and it placed `fast-tier` on the landed-first-slice ground
without deciding whether "the fast tier" in DR-0029's sentence covers that row. The cut of
2026-12-18 moves all three by the owner's decision recorded in DR-0048, not by the slip order.

**Destination.** 0.2.1's first batch is these eight in this order; each returns when its Change
has a converged design and a size measured at a cut, by DR-0029's entry rule.

**Alternatives rejected.** Leaving the eight and taking the 12-19 slip: the slip order reaches
only `gate-reuse`, and the freeze becomes a reading no row left in the gate can meet. Cutting only
the rows the protection sentence does not name: it leaves five rows against a line of 0 in eight
days, three of them unclaimed open or first-slice rows. A third date: DR-0029 forbids it.

## Risks / Trade-offs

**The two kept rows may still miss 12-26.** Then DR-0040's revisit applies: a kept row not done
at the freeze reading leaves by waiver and the release entry names it, as `residue-class` did.

**0.2.0 ships smaller.** It keeps the two kept rows and lacks the eight rows' parts above,
among them release provenance of R8's kind and the reference workstation.

**0.2.1 inherits eight rows at once.** The batch is sized at its cut; a row without a converged
design moves one batch that day.
