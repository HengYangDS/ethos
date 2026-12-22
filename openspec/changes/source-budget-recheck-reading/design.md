# Design

## Context

See the [proposal](proposal.md), DR-0047 and the 12-17 retrospective's F-1. The source-budget
reading is computed by `source_budget_report` in `src/ethos/domain/source_budget/measurement.py`,
whose policy comes from `.config/checks/format-selection/policy.toml` `[source_budget]` through
`policy_for_root` in `src/ethos/repository/policy/quality/source_budget.py`. The report already
carries an `advisory_gaps` list; it is always empty today, and the gate runner
(`ethos.adapters.gates.verification.provider_reports`) does not read it: it folds `required_gaps`,
`warnings` and `diagnostics` into the verdict, and records the whole report under the gate's
`verification.providers`.

Readings at `1d9326c15` on 2026-12-21: product 90,695 of 95,000, tests 127,576 of 130,000, tools
8,828 of 10,000; `VERSION` is `0.2.0-beta.17`, and the tags end at `v0.2.0-beta.17`.

## Goals / Non-Goals

**Goals:**

- The recheck point DR-0047 names (93,000 for the product, or a new product version) is read from
  the declaration and reported by the report that already measures the budget.
- The verdict, `required_gaps`, limits and the gate runner stay unchanged.

**Non-Goals:**

- A new gate, a new refusal, or a change to any limit.
- A reading of the 0.3.0 reduction, which the report cannot observe.
- Closing `RetirementOperation.tree` (item 9 of the plan).

## Decisions

1. **The declaration names the recheck point and the reviewed version.**
   - `[source_budget]` gains `recheck = { python_product = 93000 }` and
     `reviewed_version = "0.2.0-beta.17"`. A repository that names neither gets no advisory.
   - **Rests on:** the spec's rule that the native source-budget declaration owns numeric limits;
     DR-0047's revisit point, which names one coordinate and a new tag.
   - **Considered:** a hard-coded 93,000 constant in the measure. Rejected: it repeats DR-0047's
     number in code and would expire the same way the 95,000 ceiling did (F-1).
   - **Considered:** reading the point from DR-0047's prose. Rejected: the decision record is
     history, not a runtime input.
2. **`Policy` validates the recheck declaration with the limits.**
   - A recheck point must name a declared terminal coordinate, be positive, and not exceed that
     coordinate's ceiling; a recheck without `reviewed_version` is malformed; `reviewed_version`
     must pass the product version's own canonical rule (`product_version_from_text` in
     `ethos.repository.release.identity`). A malformed declaration fails closed as
     `source_budget_policy_invalid:shape`, as other malformed policy fields already do.
   - **Rests on:** the spec's "missing required limits, unknown coordinates, and malformed numeric
     limits fail closed".
3. **The report lists due rechecks in `advisory_gaps`.**
   - For each declared `recheck` coordinate whose enforced value is at or above its point, the
     report adds `source_budget_recheck_due:<name>:<enforced>>=<point>`. When `reviewed_version`
     is declared and the tracked `VERSION` differs, it adds
     `source_budget_recheck_due:version:<version>!=<reviewed>`; when `VERSION` cannot be read
     (`product_version` refuses), it adds `source_budget_recheck_version_unreadable`.
   - **Rests on:** DR-0035, that a rule entering in the reporting state and changing no verdict is
     not a new rule of the freeze; the gate runner reads `advisory_gaps` nowhere, so the verdict
     cannot move. Rejected `warnings` because the gate runner turns them into
     `gate_provider_warning` gaps that block.
   - **Trade-off:** the advisory reaches a person through `source_budget_report` and through the
     gate JSON's `verification.providers[].report.advisory_gaps`; the gate's human summary does
     not print it.
4. **A new record, DR-0050, updates DR-0047: its open cleanup line closes and its revisit point
   is the report's.**
   - DR-0031 fixes an accepted record at acceptance and lets a later record update a marked part
     of it. DR-0050 states that the cleanup landed as `1d9326c15` (product 90,700 to 90,695,
     tests 127,589 to 127,576) and that the report reads the revisit point; DR-0047 gains
     `updated_by: DR-0050` and the marks `(Replaced by DR-0050)` on the cleanup item and
     `(Added to by DR-0050)` on the revisit sentence. DR-0052 records that the beta.18 tag-day
     record was first numbered DR-0050 and was renumbered to DR-0052 before it landed, because
     this Change keeps DR-0050.

## Risks / Trade-offs

- **The version trigger stays due until reviewed.** After the next `VERSION` bump the advisory
  stays in every report until `reviewed_version` is updated in the same declaration; that is the
  intended reminder and changes no verdict.
- **The advisory is invisible to `prove --gate`'s summary text.** A reader of the human output
  alone does not see it; the JSON provider report and `source_budget_report` carry it.
- **The 0.3.0 reduction trigger is not observed.** Nothing in the tree marks that reduction; a
  reviewer still relies on DR-0047 for it.
