# Design

## Context

See [the proposal](proposal.md), DR-0047 and DR-0050. The source-budget report
(`source_budget_report` in `src/ethos/domain/source_budget/measurement.py`) reads
`.config/checks/format-selection/policy.toml` `[source_budget]`: the `terminal` ceilings,
`recheck = { python_product = 93000 }` and `reviewed_version`. DR-0050 made the report list a
due recheck in `advisory_gaps` without changing the verdict.

Readings at `4521849e0` on 2026-12-23 (`ethos prove --gate source-budget --host --execute
--json`): verdict pass, state clean, `required_gaps []`; enforced product 91,239 of 95,000
(3,761 free), tests 128,113 of 130,000 (1,887 free), tools 8,830 of 10,000 (1,170 free);
`advisory_gaps` one line, `source_budget_recheck_due:version:0.2.0!=0.2.0-beta.17`. `VERSION`
is `0.2.0`; the tag `v0.2.0` names `4521849e0`.

Readings at `1d9326c15` on 2026-12-21 (DR-0050): product 90,695, tests 127,576, tools 8,828.
Since then the product grew 544, the tests 537 and the tools 2.

## Goals / Non-Goals

**Goals:**

- Make the review DR-0047 asks for at the 0.2.0 tag and record it in DR-0054.
- Bring `reviewed_version` to the tracked product version so the report stops listing the
  version line.

**Non-Goals:**

- Moving any ceiling, the recheck point or a limit: DR-0010 needs a measured removal first, and
  no lane is blocked.
- Changing code, tests, gates or the report's behavior.

## Decisions

- **The ceilings stay at 95,000, 130,000 and 10,000.** No lane is blocked: the product has
  3,761 free, the tests 1,887 and the tools 1,170. DR-0010 allows a step only after the growing
  owner retires proved duplication and a measured removal; there is nothing to make room for.
  Alternative: take a step now — rejected, nothing needs it and no removal was measured.
- **`reviewed_version` becomes `0.2.0`.** DR-0050 says the version line stays due from the next
  `VERSION` bump until a review updates `reviewed_version`; this review is that update.
  Alternative: leave it at `0.2.0-beta.17` — rejected, the report would keep a due line for a
  review that has been made.
- **Record the review in a new decision record, DR-0054, not in DR-0047's prose.** DR-0047's
  revisit says the review starts from its readings; DR-0050 already updated it through a new
  record with `updated_by` and a mark, and the same form is kept.

## Risks / Trade-offs

- [The next `VERSION` bump makes the version line due again] → that is the design: the report
  raises it and the next review brings `reviewed_version` along.
- [Two ceilings are nearly full: tests 1,887 free, tools 1,170 free] → the review records the
  readings; growth past a ceiling needs its own review under DR-0010.

## Migration Plan

None: one declaration value and two documents; rollback is the reverse edit.
