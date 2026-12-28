---
subject: ethos:decision:product-budget-step-100
role: decision
state: canonical
decision_id: DR-0060
decision_status: accepted
date: 2026-12-28
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates:
    - DR-0047
    - DR-0059
---

# DR-0060: The Product Ceiling Moves to 100,000 Because Removal Cannot Make the Room

Purpose: preserve the DR-0010 product budget review that 统筹规划 asked for on 2026-12-28
before `quality-gate-tightening` 2.2: the readings, what was read for removal first, why the
product ceiling moves one more 5,000 step, and when to look again.

See also: [DR-0010: Source-budget non-compensation](dr-0010-source-budget-non-compensation.md),
[DR-0019: The source budget counts code, not layout](dr-0019-layout-invariant-source-budget.md),
[DR-0047: The Product Ceiling Moves to 95,000 Because Removal Cannot Make the
Room](dr-0047-product-budget-step-95.md), whose step and whose revisit point this record
replaces, [DR-0059: The 0.3.0-beta.3 Budget Recheck Keeps the Ceilings and Brings the Reviewed
Version Along](dr-0059-budget-recheck-0-3-0-beta-3.md), whose ceiling sentence this record
updates, and the `product-budget-step-100` OpenSpec Change.

## Context

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication and
superseded mechanics. The owner asked on 2026-11-26 for redundant code and parallel
implementations to be removed before any step, allowing one only where removal cannot make the
room, and delegated on 2026-11-25 that a measured batch which does not fit takes that order
without coming back to him. DR-0047 took the product ceiling from 90,000 to 95,000 on
2026-12-17 after a scan of `src/ethos` and a fresh read-only pass over the waiting lane's
diff; DR-0056, DR-0058 and DR-0059 kept the ceiling at 95,000.

On 2026-12-28 统筹规划 decided that `quality-gate-tightening` 2.2 (A2–A8, estimated product
1,020 line-equivalents) lands in full scope, with no scope cut: measure first, delete
accidental complexity in the scope if there is any, otherwise take one step.

On 2026-12-28 the source-budget gate was run on this host at `dev` `80df1fc9c`: verdict pass,
state clean, no required gaps; enforced product 94,580 of 95,000 (420 free), tests 130,677 of
135,000 (4,323 free), tools 8,831 of 10,000 (1,169 free); `advisory_gaps` []. The room of 420
does not cover the estimated 1,020.

## Decision

- **The removal read.** A read-only scan of `src/ethos` at `80df1fc9c` parsed 4,006 top-level
  definitions: no definition is named nowhere else (the 29 names not matched in `src/ethos`
  are provider entry points named by dotted path in `system/*.toml`, or public functions used
  by `tests/` and `tools/`), and no two function bodies of three or more statements are
  identical. The scope A2–A8 touch (gate declarations, gate adapters and proof wiring) holds
  no removable accidental complexity that makes the room.
- **The step.** The product ceiling moves one step, from 95,000 to 100,000 line-equivalents.
  The tests ceiling 135,000 and the tools ceiling 10,000 stay.
- **The recheck point.** `recheck.python_product` moves from 94,750 to 97,300 (2,700 free
  under the new ceiling, about half the 5,420 free the reading leaves after the step, as
  DR-0056 and DR-0058 set their points at about half the room). `recheck.python_tests` stays
  133,000. `reviewed_version` stays 0.3.0-beta.3.
- **What this admits.** Room for `quality-gate-tightening` 2.2 in full scope: 5,420 free
  after the step against the 1,020 estimate. Each later G-20 Change brings its own review
  under DR-0010.
- **No new gate or refusal.** No code, test, limit or verdict changes.

## Alternatives Rejected

- **Cut the scope of 2.2.** Rejected by 统筹规划: the A2–A8 items are one batch of zero-cost
  gate activation, and a partial batch leaves the proof set half wired.
- **Hold 2.2 until a cleanup makes the room.** Rejected: the scan found no removable
  accidental complexity in the scope, and no cleanup lane is planned for it.
- **Two steps at once.** Rejected: DR-0010 allows one reviewed step at a time.
- **Raise the tests ceiling too.** Rejected: the tests have 4,323 free against the 393
  estimate.

## Consequences and Boundary

- After the landing the product has 5,420 free at `dev` `80df1fc9c` against the 1,020
  estimate of 2.2; the next product review is due at 97,300 and the next tests review at
  133,000, read by the report.
- The step makes room without making the product smaller; the next review starts from the
  readings in this record.
- This record admits no growth by itself. Each later step needs its own review and a measured
  removal.
- Of DR-0047, this record replaces the step and the revisit point; of DR-0059, the ceiling
  sentence. The rest of both stands as written.

## Evidence and Revisit

Decided on 2026-12-28 by the session that builds the product under 统筹规划's decision of
2026-12-28 and the owner's delegation of 2026-11-25. Measurements: the source-budget gate run
on this host at `dev` `80df1fc9c`; the scan of `src/ethos` at `80df1fc9c` for definitions named
nowhere else and identical function bodies; the 1,020 estimate of `quality-gate-tightening`.
Revisit when the product reaches 97,300, when the tests reach 133,000, or when the 0.3.0
reduction lands, whichever comes first. That review starts from the readings above.
