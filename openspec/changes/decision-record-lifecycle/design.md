# Design: Decision Record Lifecycle

## Context

See `proposal.md`, Why. The form's life section (`docs/governance/docs-registry.md`, "The life of a
record") already fixes what a superseded record carries: `decision_status: superseded`,
`relations.superseded_by`, and a banner under the title that names the successor and the day it was
accepted, plus an index row reading `Superseded by DR-MMMM`.

Read on 2026-12-14 at dev 5470e3dc2 (12:0x local): `docs/decisions/` holds 36 records. Eleven name a
successor in `relations.updated_by` — DR-0010→DR-0019, DR-0019→DR-0023, DR-0020→DR-0025,
DR-0021→DR-0026, DR-0023→DR-0028, DR-0025→DR-0036, DR-0027→DR-0042, DR-0028→DR-0033,
DR-0033→DR-0039, DR-0034→DR-0037, DR-0039→DR-0043. Five carry an empty `updated_by` (DR-0011,
DR-0012, DR-0015, DR-0026, DR-0029). The plan of 2026-12-09 (`plan-20261209-fleet.md` row C5)
counted 14 with a successor.

The two numbers part company on what was counted. Sixteen files carry the `updated_by` key today;
two of them gained it on 2026-12-13 (DR-0027 by DR-0042 in `fd687d0c0`, DR-0039 by DR-0043 in
`67e72ff4f`), so fourteen carried it on 2026-12-09, which is the plan's number. Five of the sixteen
name no successor (DR-0011, DR-0012, DR-0015, DR-0026, DR-0029), and an empty field marks nothing.
This change marks the eleven that name one: the plan's eleven of that day plus the two that gained
a successor after it, and none of the five empty ones.

## Goals / Non-Goals

- Goal: every record whose own `relations.updated_by` names a successor carries the three marks and
  the index row, in one commit, so no reader meets a half-marked record.
- Non-goal: marking a record whose successor is only implied by a `updates:` line in another record;
  rewriting a body; removing or restoring a record (DR-0031).

## Decisions

1. **The records' own fields decide, not the plan's number.** The lane reads the 14 the plan counted
   against today's tree and writes the difference into this design before marking anything; a record
   is marked only when its file names its successor.
2. **Successor dates come from the successor record.** The banner carries the successor's own
   `date`, as the form's example does (DR-0004's banner names DR-0009's date), not the day of
   this change.
3. **Chains name the direct successor.** DR-0010 names DR-0019, not DR-0043: each record's banner
   and index row name what replaced it, and the chain is read by following the links.

## Risks / Trade-offs

- A record whose successor is later itself superseded misleads nobody → it keeps naming its direct
  successor, which is how the chain stays readable.
- The index table is wide and hand-wrapped → only the status cells change; the row layout stays
  as it is, and the docs formatter's width rule applies to the changed lines.
