---
subject: ethos:decision:budget-recheck-0-3-0-beta-3
role: decision
state: canonical
decision_id: DR-0059
decision_status: accepted
date: 2026-12-28
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates:
    - DR-0058
  updated_by: DR-0060
---

# DR-0059: The 0.3.0-beta.3 Budget Recheck Keeps the Ceilings and Brings the Reviewed Version Along

Purpose: preserve the review DR-0050 asks for when the tracked `VERSION` differs from the
reviewed version: the readings at the 0.3.0-beta.3 release, why no ceiling and no recheck point
moves, the reviewed version the source-budget declaration now names, and the room the G-20
quality Changes have.

See also: [DR-0058: The 0.3.0-beta.1 Product Recheck Keeps the Ceilings and Moves the Product
Point](dr-0058-budget-recheck-0-3-0-beta-1-product.md), whose reviewed-version sentence this
record updates, [DR-0050: The Budget Recheck Point Is Read by the Report, and the Cleanup Line
Is Closed](dr-0050-budget-recheck-read-by-the-report.md), which moved the point and the version
into the declaration and the report, [DR-0054: The 0.2.0 Budget Review Keeps the Ceilings and
Brings the Reviewed Version Along](dr-0054-budget-review-0-2-0.md), the earlier review a
differing tracked `VERSION` opened, and [DR-0010: Source-budget
non-compensation](dr-0010-source-budget-non-compensation.md).

## Context

DR-0058, decided on 2026-12-27, kept `reviewed_version` at 0.3.0-beta.1 because `VERSION` had
not moved, kept the ceilings at 95,000 product, 135,000 tests and 10,000 tools, and set
`recheck` to `{ python_product = 94750, python_tests = 133000 }`. Under DR-0050 the report lists
a tracked `VERSION` other than `reviewed_version` in `advisory_gaps` without changing its
verdict, and the version line stays due from the next `VERSION` bump until a review updates
`reviewed_version`.

On 2026-12-28 the source-budget gate was run on this host at `dev` `ecb37f203`: verdict pass,
state clean, no required gaps; enforced product 94,580 of 95,000 (420 free), tests 130,677 of
135,000 (4,323 free), tools 8,831 of 10,000 (1,169 free); `VERSION` is `0.3.0-beta.3` and
`advisory_gaps` holds `source_budget_recheck_due:version:0.3.0-beta.3!=0.3.0-beta.1`. Neither
recheck point is reached: the product is 170 below 94,750 and the tests 2,323 below 133,000, so
no coordinate line is listed. Since the reading of 2026-12-27 at `dev` `d9f3e581e` (product
94,539, tests 130,521, tools 8,831) the product grew 41, the tests 156 and the tools stayed.
The version line is due, so the review is due.

## Decision

- **The ceilings stay.** The product stays at 95,000, the tests at 135,000 and the tools at
  10,000 line-equivalents. No step is taken here.
- **The recheck points stay.** `recheck` stays `{ python_product = 94750, python_tests = 133000 }`.
  A point moves only when a reading reaches it; this version-triggered review keeps it, as
  DR-0054 kept its point at the 0.2.0 tag.
- **The reviewed version moves to 0.3.0-beta.3.** `.config/checks/format-selection/policy.toml`
  `[source_budget] reviewed_version` becomes `"0.3.0-beta.3"`, so the report stops listing the
  version line until the next tracked `VERSION` bump.
- **The room the G-20 quality Changes have.** At `dev` `ecb37f203` the product has 420 free
  line-equivalents, the tests 4,323 and the tools 1,169. The tests room covers the tests
  estimate of `quality-gate-tightening` (393 free lines at the 12-24 reading); the product room
  does not cover its product estimate (1,020 free lines). A Change that needs more product room
  brings its own review under DR-0010 with a measured removal first, or cuts scope; a 5,000
  step only where removal truly cannot make the room.
- **No new gate or refusal.** No code, test, limit or verdict changes.

## Alternatives Rejected

- **Take a ceiling step now.** Rejected: DR-0010 allows a step only after the growing owner
  retires proved duplication and a measured removal; this review performed no removal, the
  G-20 Changes ahead include dead-code and size retirement, and no lane is blocked yet.
- **Move the recheck points closer to the ceilings.** Rejected: neither point is reached, and a
  version-triggered review leaves the points as they are (DR-0054).
- **Leave `reviewed_version` at 0.3.0-beta.1.** Rejected: DR-0050 keeps the version line due
  until a review updates it, and this is that review.
- **Drop the version line from the report.** Rejected: the tag is exactly when the review is
  due.

## Consequences and Boundary

- After the landing, the report stops listing the version line. The next product review is due
  at 94,750 and the next tests review at 133,000, read by the report.
- The product has 420 free at `dev` `ecb37f203`, the tests 4,323 and the tools 1,169. Growth
  past any ceiling needs its own review under DR-0010.
- The ceilings stay at their values and this record admits no growth by itself.
- This record updates DR-0058's reviewed-version sentence and leaves the rest of it in force.

## Evidence and Revisit

Decided on 2026-12-28 by the session that builds the product, for the G-20 budget recheck. The
readings are the source-budget gate run on this host at `dev` `ecb37f203`. Revisit when the
product reaches 94,750, when the tests reach 133,000, or when the 0.3.0 reduction lands,
whichever comes first. That review starts from the readings in this record.
