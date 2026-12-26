---
subject: ethos:decision:budget-review-0-3-0
role: decision
state: canonical
decision_id: DR-0056
decision_status: accepted
date: 2026-12-24
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates:
    - DR-0047
    - DR-0054
  updated_by: DR-0058
---

# DR-0056: The 0.3.0-beta.1 Budget Review Keeps the Ceilings and Moves the Recheck Points

Purpose: preserve the review DR-0047 asks for when the product reaches 93,000 line-equivalents:
the readings at that point, why no ceiling moves, the recheck points that come next, and how the
tests' remaining room is handled.

See also: [DR-0047: The Product Ceiling Moves to 95,000 Because Removal Cannot Make the
Room](dr-0047-product-budget-step-95.md), whose revisit point this record answers, [DR-0054: The
0.2.0 Budget Review Keeps the Ceilings and Brings the Reviewed Version
Along](dr-0054-budget-review-0-2-0.md), whose recheck point this record moves, [DR-0050: The
Budget Recheck Point Is Read by the Report, and the Cleanup Line Is
Closed](dr-0050-budget-recheck-read-by-the-report.md), which moved the point into the
declaration and the report, and [DR-0057: The Test Ceiling Moves to 135,000 Because Removal
Cannot Make the Room](dr-0057-test-budget-step-135.md), which moved the tests ceiling and set
the tests revisit point at 133,000.

## Context

DR-0047 set the next review at whichever comes first: the product reaches 93,000 line-equivalents,
0.2.0 is tagged, or the 0.3.0 reduction lands. DR-0054 answered the 0.2.0 tag at `4521849e0`
(enforced product 91,239, tests 128,113, tools 8,830) and left the recheck point at 93,000 for the
product. Under DR-0050 the source-budget declaration owns the point: `[source_budget] recheck`
names a coordinate and its point, `reviewed_version` names the version last reviewed, and the
report lists each reached point and a differing tracked `VERSION` in `advisory_gaps` without
changing its verdict.

On 2026-12-24 the source-budget gate was run on this host at two heads. At `dev` `03961ef13` it
reported: verdict pass, state clean, no required gaps; enforced product 91,762 of 95,000 (3,238
free), tests 128,902 of 130,000 (1,098 free), tools 8,834 of 10,000 (1,166 free); `VERSION` was
`0.3.0-beta.1`; the 93,000 product point was not reached on `dev`. At the head `61334b8da` of
the lane `history-rebuild-apply`, which was queued to land before the 0.3.0-beta.1 tag, it
reported: verdict pass; enforced product 93,980 of 95,000 (1,020 free), tests 129,607 of 130,000
(393 free), tools 8,831 of 10,000 (1,169 free); `advisory_gaps` held
`source_budget_recheck_due:python_product:93980>=93000` and the version line. The product
recheck point was reached at that head, so the review is due.

On 2026-12-26 the gate was run again on this host at `dev` `6bc2c1337`, after the
`v0.3.0-beta.1` tag and after DR-0057 moved the tests ceiling to 135,000: verdict pass, state
clean, no required gaps; enforced product 94,054 of 95,000 (946 free), tests 129,954 of 135,000
(5,046 free), tools 8,831 of 10,000 (1,169 free); `VERSION` is `0.3.0-beta.1`; under the
unlanded declaration `advisory_gaps` holds `source_budget_recheck_due:python_product:94054>=93000`
and the version line, and the tests read 129,954, already past the earlier 129,900 point. DR-0057
set its own tests revisit point at 133,000.

## Decision

- **The ceilings stay.** The product stays at 95,000 and the tools at 10,000 line-equivalents;
  the tests ceiling is 135,000, moved by DR-0057 on 2026-12-26 and not moved again by this
  record. No step is taken here.
- **The reviewed version moves to 0.3.0-beta.1.** `.config/checks/format-selection/policy.toml`
  `[source_budget] reviewed_version` becomes `"0.3.0-beta.1"`, so the report stops listing the
  version line until the next tracked `VERSION` bump.
- **The recheck points move.** `recheck` becomes
  `{ python_product = 94500, python_tests = 133000 }`. The next product review is due when the
  product reaches 94,500 (500 free under the ceiling); the next tests review is due when the
  tests reach 133,000, the point DR-0057 names, 2,046 free under the 135,000 ceiling. The 0.3.0
  reduction stays a trigger in DR-0047's prose. (The product point is replaced by
  [DR-0058](dr-0058-budget-recheck-0-3-0-beta-1-product.md): 94,750.)
- **The tests' room.** At `dev` `6bc2c1337` the tests read 129,954 of 135,000, 5,046 free; the
  earlier 393 free figure and the 129,900 point are answered by DR-0057 and this record. The
  tests ceiling stays at 135,000: a Change that needs more test room brings its own review under
  DR-0010 with a measured removal first, and a 5,000 step only where removal truly cannot make
  the room.
- **No new gate or refusal.** No code, test, limit or verdict changes.

## Alternatives Rejected

- **Take a ceiling step now.** Rejected: DR-0010 allows a step only after the growing owner
  retires proved duplication and a measured removal; the product has 946 free and the tools
  1,169, no lane is blocked, and DR-0057 already took the tests step.
- **Leave the product recheck point at 93,000.** Rejected: the point is reached on `dev`, and a
  point already reached would keep the report due on every reading after it.
- **Leave the tests recheck point at 129,900.** Rejected: the tests already read 129,954 at
  `dev` `6bc2c1337`, so the point is reached on landing, and DR-0057 names 133,000 as the tests
  revisit point; the declaration follows that one number.
- **Leave `reviewed_version` at 0.2.0.** Rejected: DR-0050 keeps the version line due until a
  review updates it, and this is that review.
- **Declare a recheck point for the tools.** Rejected: the tools have 1,169 free and no tools
  change is near; a point with no coming lane would be a number nobody acts on.

## Consequences and Boundary

- After the landing, the report stops listing the product point and the version line. The next
  product review is due at 94,500 and the next tests review at 133,000, read by the report.
- The product has 946 free at `dev` `6bc2c1337`, the tests 5,046 and the tools 1,169. Growth
  past any ceiling needs its own review under DR-0010.
- The product and tools ceilings stay at their 0.2.0 values and the tests ceiling at DR-0057's
  135,000; this record admits no growth by itself.
- This record updates DR-0047's revisit sentence and DR-0054's recheck point and next-review
  sentence, and leaves the rest of both in force.

## Evidence and Revisit

Decided on 2026-12-24 by the session that owns the contract documents, and re-read on
2026-12-26 at `dev` `6bc2c1337` after `v0.3.0-beta.1` and DR-0057. The readings are the
source-budget gate run on this host at `dev` `03961ef13`, at the head `61334b8da` of the lane
`history-rebuild-apply`, and at `dev` `6bc2c1337`. Revisit when the product reaches 94,500, when
the tests reach 133,000, or when the 0.3.0 reduction lands, whichever comes first. That review
starts from the readings in this record. Reviewed again by
[DR-0058](dr-0058-budget-recheck-0-3-0-beta-1-product.md): the ceilings stay and the product
recheck point moves to 94,750.
