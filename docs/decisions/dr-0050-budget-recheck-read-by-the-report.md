---
subject: ethos:decision:budget-recheck-read-by-the-report
role: decision
state: canonical
decision_id: DR-0050
decision_status: accepted
date: 2026-12-21
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates: DR-0047
---

# DR-0050: The Budget Recheck Point Is Read by the Report, and the Cleanup Line Is Closed

Purpose: preserve the closing of the cleanup line DR-0047 left open, and the move of DR-0047's
revisit point from its prose into the source-budget declaration and report.

See also: [DR-0047: The Product Ceiling Moves to 95,000 Because Removal Cannot Make the
Room](dr-0047-product-budget-step-95.md), whose open cleanup line and revisit point this record
updates, and [DR-0010: Source-budget non-compensation](dr-0010-source-budget-non-compensation.md).

## Context

DR-0047 moved the product ceiling to 95,000 on 2026-12-17. Two of its sentences looked past that
step. One left the cleanup the owner asked for on 2026-11-26 open. The other named the revisit
point only in prose: when the product reaches 93,000, when 0.2.0 is tagged, or when the 0.3.0
reduction lands, whichever comes first.

The 12-17 retrospective recorded the cost under F-1: the 90,000 ceiling stopped a ready lane whose
reading was 89,833 of 90,000, and no reading said the review point had passed. Item 8 of the 12-19
plan asked for the recheck point to be read by its owner instead of by a person remembering it.

On 2026-12-21 the cleanup asked for on 2026-11-26 landed as `1d9326c15`, Change
`redundancy-cleanup`: the product moved from 90,700 to 90,695 line-equivalents and the tests from
127,589 to 127,576. The same day's reading at that commit is 90,695 of 95,000 for the product,
127,576 of 130,000 for the tests and 8,828 of 10,000 for the tools; `VERSION` is `0.2.0-beta.17`
and the tags end at `v0.2.0-beta.17`.

## Decision

- **The cleanup line is closed.** The cleanup DR-0047 recorded as open landed as `1d9326c15`.
- **The report reads the revisit point.** `.config/checks/format-selection/policy.toml`
  `[source_budget]` declares a recheck point for `python_product` at 93000 and the reviewed
  version 0.2.0-beta.17. `Policy` validates both with the limits, and
  `source_budget_report` lists a reached recheck coordinate as
  `source_budget_recheck_due:<name>:<enforced>>=<point>` and a tracked `VERSION` other than
  `reviewed_version` as `source_budget_recheck_due:version:<version>!=<reviewed>` in
  `advisory_gaps`. It adds these lines without changing its verdict, its required gaps or its
  limits: a rule in the reporting state under DR-0035.
- **What stays as DR-0047 wrote it.** The 0.3.0 reduction trigger is not observed by the report and
  stays in this record's prose. The version line stays due from the next `VERSION` bump until a
  review updates `reviewed_version`.
- **No new gate or refusal.** No limit, gate, or refusal changes.

## Alternatives Rejected

- **Leave the revisit point in DR-0047's prose only.** Rejected: that is the state F-1 recorded,
  where the review point is raised only by a person who remembers the record.
- **Report the point as a gate warning or a refusal.** Rejected: the gate runner turns a warning
  into a blocking gap, which would add a new rule inside DR-0029's freeze; a narrowing or a ruled
  defect fix is what the freeze admits.
- **Hard-code 93,000 in the measure.** Rejected: it repeats DR-0047's number in code, and the
  constant would expire as the ceiling did.

## Consequences and Boundary

- The cleanup is done as the `redundancy-cleanup` Change measured it; later growth still needs its
  own review and measured removal, as DR-0047 requires.
- A reader of `source_budget_report` or of the gate report's provider data sees a due recheck; the
  gate's human summary does not print `advisory_gaps` and the verdict does not move.
- This record updates two parts of DR-0047 and leaves the rest of it in force.

## Evidence and Revisit

Decided by the owner's delegation of 2026-11-25, with his 「继续推进」 of 2026-12-21 14:01:32;
prepared for the record by the session that builds the product. Readings: the source-budget report
at `1d9326c15` and at the lane tree on 2026-12-21, and the landing and counts of
`redundancy-cleanup`, recorded in the `source-budget-recheck-reading` Change's design. Revisit with
DR-0047's next review.
