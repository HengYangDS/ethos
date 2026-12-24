---
subject: ethos:decision:budget-review-0-2-0
role: decision
state: canonical
decision_id: DR-0054
decision_status: accepted
date: 2026-12-23
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates: DR-0047
  updated_by: DR-0056
---

# DR-0054: The 0.2.0 Budget Review Keeps the Ceilings and Brings the Reviewed Version Along

Purpose: preserve the review DR-0047 asks for at the 0.2.0 tag: the readings at that tag, why no
ceiling moves, and the reviewed version the source-budget declaration now names.

See also: [DR-0047: The Product Ceiling Moves to 95,000 Because Removal Cannot Make the
Room](dr-0047-product-budget-step-95.md), whose revisit point this record answers, and
[DR-0050: The Budget Recheck Point Is Read by the Report, and the Cleanup Line Is
Closed](dr-0050-budget-recheck-read-by-the-report.md), which moved that point into the declaration
and the report.

## Context

DR-0047 set the next review at whichever comes first: the product reaches 93,000 line-equivalents,
0.2.0 is tagged, or the 0.3.0 reduction lands. DR-0050 made the declaration own the point
(a recheck point for `python_product` at 93000, and `reviewed_version` at 0.2.0-beta.17) and the
report list
a due recheck in `advisory_gaps`. On 2026-12-23 the tag `v0.2.0` was made at `4521849e0`
(`VERSION` is `0.2.0`), and the source-budget report at that head lists
`source_budget_recheck_due:version:0.2.0!=0.2.0-beta.17`: the review is due.

The source-budget gate, run on this host at `4521849e0` on 2026-12-23, reports: verdict
pass, state clean, no required gaps; enforced product 91,239 of 95,000 (3,761 free), tests
128,113 of 130,000 (1,887 free), tools 8,830 of 10,000 (1,170 free).
The enforced product value is below the 93,000 recheck point, so no coordinate line is raised.
The reading at `1d9326c15` on 2026-12-21 (DR-0050) was 90,695 product, 127,576 tests and 8,828
tools; since then the product grew 544, the tests 537 and the tools 2.

## Decision

- **The ceilings stay.** The product stays at 95,000, the tests at 130,000 and the tools at
  10,000 line-equivalents; the recheck point stays at 93,000 for the product.
  (Replaced by [DR-0056](dr-0056-budget-review-0-3-0.md).)
- **The reviewed version moves to 0.2.0.** `.config/checks/format-selection/policy.toml`
  `[source_budget] reviewed_version` becomes `"0.2.0"`, so the report stops listing the version
  line until the next tracked `VERSION` bump.
- **No new gate or refusal.** No code, test, limit or verdict changes.

## Alternatives Rejected

- **Take a budget step now.** Rejected: DR-0010 allows a step only after the growing owner
  retires proved duplication and a measured removal, and no lane is blocked (the product has
  3,761 free).
- **Leave `reviewed_version` at `0.2.0-beta.17`.** Rejected: DR-0050 keeps the version line due
  until a review updates it, and this is that review.
- **Drop the version line from the report.** Rejected: the tag is exactly when the review is
  due.

## Consequences and Boundary

- The next review is DR-0047's remaining points: the product reaches 93,000, or the 0.3.0
  reduction lands. The version line returns at the next `VERSION` bump.
  (Replaced by [DR-0056](dr-0056-budget-review-0-3-0.md).)
- Two ceilings are nearly full: tests 1,887 free and tools 1,170 free. Growth past either needs
  its own review under DR-0010.

## Evidence and Revisit

Decided by the session that builds the product, under the owner's delegation of 2026-12-05. The
readings are the source-budget report at `4521849e0`, the commit of the tag `v0.2.0`, on
2026-12-23. Revisit with DR-0047's next review.
