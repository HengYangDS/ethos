---
subject: ethos:decision:budget-recheck-0-3-0-beta-1-product
role: decision
state: canonical
decision_id: DR-0058
decision_status: accepted
date: 2026-12-27
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates:
    - DR-0047
    - DR-0056
  updated_by: DR-0059
---

# DR-0058: The 0.3.0-beta.1 Product Recheck Keeps the Ceilings and Moves the Product Point

Purpose: preserve the review DR-0056 asks for when the product reaches 94,500 line-equivalents:
the readings at that point, why no ceiling moves, the recheck point that comes next, and the room
the quality Changes have.

See also: [DR-0047: The Product Ceiling Moves to 95,000 Because Removal Cannot Make the
Room](dr-0047-product-budget-step-95.md), whose revisit point this record answers, [DR-0056: The
0.3.0-beta.1 Budget Review Keeps the Ceilings and Moves the Recheck
Points](dr-0056-budget-review-0-3-0.md), whose product recheck point this record moves, [DR-0050:
The Budget Recheck Point Is Read by the Report, and the Cleanup Line Is
Closed](dr-0050-budget-recheck-read-by-the-report.md), which moved the point into the
declaration and the report, and [DR-0057: The Test Ceiling Moves to 135,000 Because Removal
Cannot Make the Room](dr-0057-test-budget-step-135.md), whose tests ceiling and 133,000 tests
point stay in force.

## Context

DR-0056, decided on 2026-12-24, left the next review at whichever comes first: the product
reaches 94,500 line-equivalents, the tests reach 133,000, or the 0.3.0 reduction lands. Under
DR-0050 the source-budget declaration owns the point: `[source_budget] recheck` names a
coordinate and its point, `reviewed_version` names the version last reviewed, and the report
lists each reached point and a differing tracked `VERSION` in `advisory_gaps` without changing
its verdict.

On 2026-12-27 the source-budget gate was run on this host at `dev` `d9f3e581e`: verdict pass,
state clean, no required gaps; enforced product 94,539 of 95,000 (461 free), tests 130,521 of
135,000 (4,479 free), tools 8,831 of 10,000 (1,169 free); `VERSION` is `0.3.0-beta.1` and the
report lists no version line; `advisory_gaps` holds
`source_budget_recheck_due:python_product:94539>=94500`. Since the reading of 2026-12-26 at
`dev` `6bc2c1337` (product 94,054, tests 129,954, tools 8,831) the product grew 485, the tests
567 and the tools stayed. The product recheck point was reached, so the review is due.

## Decision

- **The ceilings stay.** The product stays at 95,000, the tests at 135,000 (moved by DR-0057
  on 2026-12-26 and not moved again by this record) and the tools at 10,000 line-equivalents.
  No step is taken here.
- **The reviewed version stays 0.3.0-beta.1.** `VERSION` has not moved since DR-0056 set
  `reviewed_version`, so the declaration keeps that value and the report still lists no
  version line.
- **The product recheck point moves to 94,750.** `recheck` becomes
  `{ python_product = 94750, python_tests = 133000 }`. The next product review is due when the
  product reaches 94,750 (250 free under the ceiling, half of the 461 free now); the tests
  point stays at 133,000, the point DR-0057 names, 2,479 above the reading now. The 0.3.0
  reduction stays a trigger in DR-0047's prose.
- **The room the quality Changes have.** At `dev` `d9f3e581e` the product has 461 free
  line-equivalents, the tests 4,479 and the tools 1,169. A Change that needs more product room
  brings its own review under DR-0010 with a measured removal first, and a 5,000 step only
  where removal truly cannot make the room.
- **No new gate or refusal.** No code, test, limit or verdict changes.

## Alternatives Rejected

- **Take a ceiling step now.** Rejected: DR-0010 allows a step only after the growing owner
  retires proved duplication and a measured removal; this review performed no removal, the
  quality Changes ahead include dead-code and size retirement, and no lane is blocked yet.
- **Leave the product recheck point at 94,500.** Rejected: the point is reached on `dev`, and
  a point already reached would keep the report due on every reading after it.
- **Set the product recheck point close to the ceiling, such as 94,900.** Rejected: it would
  fire only when 100 line-equivalents remain, after a Change could still cut scope; 94,750 is
  about half the remaining room, as 94,500 was at DR-0056.
- **Declare a recheck point for the tools.** Rejected: the tools have 1,169 free and no tools
  change is near; a point with no coming lane would be a number nobody acts on.

## Consequences and Boundary

- After the landing, the report stops listing the product point. The next product review is due
  at 94,750 and the next tests review at 133,000, read by the report.
- The product has 461 free at `dev` `d9f3e581e`, the tests 4,479 and the tools 1,169. Growth
  past any ceiling needs its own review under DR-0010.
- The product and tools ceilings stay at their 0.2.0 values and the tests ceiling at DR-0057's
  135,000; this record admits no growth by itself.
- This record updates DR-0047's product revisit point and DR-0056's product recheck point and
  next-review sentence, and leaves the rest of both in force.

## Evidence and Revisit

Decided on 2026-12-27 by the session that owns the contract documents. The readings are the
source-budget gate run on this host at `dev` `d9f3e581e`. Revisit when the product reaches
94,750, when the tests reach 133,000, or when the 0.3.0 reduction lands, whichever comes first.
That review starts from the readings in this record.
