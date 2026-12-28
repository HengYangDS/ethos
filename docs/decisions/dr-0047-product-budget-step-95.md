---
subject: ethos:decision:product-budget-step-95
role: decision
state: canonical
decision_id: DR-0047
decision_status: accepted
date: 2026-12-17
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates: DR-0036
  updated_by:
    - DR-0050
    - DR-0054
    - DR-0056
    - DR-0058
    - DR-0060
---

# DR-0047: The Product Ceiling Moves to 95,000 Because Removal Cannot Make the Room

Purpose: preserve the review that DR-0036's revisit point required, what was read for removal
first, why the product ceiling moved one more 5,000 step, and when to look again.

See also: [DR-0010: Source-budget non-compensation](dr-0010-source-budget-non-compensation.md),
[DR-0019: The source budget counts code, not layout](dr-0019-layout-invariant-source-budget.md),
[DR-0036: The product ceiling moves to 90,000, decided before its
review](dr-0036-product-budget-step-90.md), whose step and whose revisit point this record replaces,
and the `product-budget-step-95` OpenSpec Change.

## Context

DR-0036 asked for a review when the product reaches 88,000 line-equivalents before the 0.3.0
reductions. On 2026-12-17 the source-budget measure read 89,833 of 90,000 at `4f99bfbfb`, the head
of `dev`, with 167 free: the revisit point was passed, and the review had not been made.

The same day the lane `docs-paradigm-terminal` read 90,051 at `1a5f4abd4`: its product code adds
218 line-equivalents (1,546 code tokens), and the lane is 51 over the ceiling. It is ready to land
otherwise: its full precheck passed on that tree (9,349 passed, one skipped, no finding), its model
review chain covers it from `candidate/dev`, and its Change is archived at that head. Its proof
(`dpt-proof2`) stopped on the ceiling alone: the source-budget gate reported
`source_budget_terminal_exceeded:python_product:90051>90000`, and the six gates that failed after it
did so on that dependency.

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication and
superseded mechanics. The owner asked on 2026-11-26 for redundant code and parallel implementations
to be removed before any step, allowing one only where removal cannot make the room, and delegated
on 2026-11-25 that a measured batch which does not fit takes that order without coming back to
him.

## Decision

- **The growing owner's own redundancy.** The lane's added product code was read over its seven
  files at `1a5f4abd4`: 1,546 code tokens, or 218 line-equivalents by the ceiling's own measure
  (`documents.py` +1,274 tokens, `gap.py` +202, `declaration.py` +79, `registry.py` +25,
  `paradigm_repair.py` +13, `repair.py` −28, `page_repair.py` −19). It is new functions, one
  helper moved between modules, new module constants and the `decision_fields` declaration check;
  each
  answers a scenario of the archived Change's spec (`document-metadata-keys`,
  `decision-record-form`, the decision fields and the byte-order mark). A scan of `src/ethos` at
  `1a5f4abd4` found no top-level definition named nowhere else and no two function bodies of three
  or more statements that are identical. Before the archive the lane had trimmed its own code:
  `page_repair._visible_status` lost its fence loop to the shared `code_block_lines` (−19 tokens),
  and `carrier_text` moved from `repair.py` to `gap.py` at the same size.
- **Why removal does not make the room.** The lane needs 51 line-equivalents (358 code tokens).
  A fresh read-only pass over the same diff found only small merges: inlining one-caller helpers
  (`_outside_repair`, `_role_fix`, `_is_day`, `_prose`), one front-matter parse shared by
  `_departure_gaps` and `_metadata_key_gaps`, one compiled record-name pattern in place of two,
  `records` as a list of numbers, a single `splitlines()` call, and shorter guards. They sum to
  about 112 tokens; the upper bound is about 115 tokens (16 line-equivalents) and a generous cap
  is 130 tokens (18 line-equivalents) against the 358 needed, which still leaves the lane 33
  line-equivalents over. Every other function and constant backs a scenario the tests assert
  directly. The product has no cleanup lane, as the suite has none, and a cut inside an archived
  Change is unowned work.
- **The step.** The product ceiling moves one step, from 90,000 to 95,000 line-equivalents.

## Alternatives Rejected

- **Hold `docs-paradigm-terminal` until a cleanup of the product makes the room:** the candidates
  return less than the need, and a lane whose proof passed on everything else would wait on cleanup
  work with no lane and no proved yield.
- **Take the step inside `docs-paradigm-terminal`:** it would put the budget decision in a Change
  about the docs paradigm, as DR-0028 found with a row.
- **Compress or relabel the lane's code:** invalid repairs under the product design contract and
  DR-0019; the measure counts code tokens, not layout.
- **Two steps at once:** DR-0010 allows one reviewed step at a time.

## Consequences and Boundary

- The ceiling leaves 5,167 free at `dev` on 2026-12-17 against the lane's 218, and the lane fits
  with 4,949 to spare.
- The step makes room without making the product smaller. The cleanup the owner asked for on
  2026-11-26 stays open, and the next review starts from the readings in this record.
  (Replaced by [DR-0050](dr-0050-budget-recheck-read-by-the-report.md).)
- This record admits no growth by itself. Each later step needs its own review and a measured
  removal.
- Of DR-0036, this record replaces the step and the revisit point. Its review, its rejected
  alternatives and its other consequences stand as written.

## Evidence and Revisit

The session that builds the product decided the step on 2026-12-17 under the owner's delegation of
2026-11-25 and the order of 2026-11-26. Measurements: the source-budget readings of 2026-12-17 at
`4f99bfbfb` and `1a5f4abd4`; the per-file token counts of the lane's product diff; the scan of
`src/ethos` at `1a5f4abd4` for definitions named nowhere else and identical function bodies; and
the fresh read-only pass over that diff for merge candidates. The
design of the `product-budget-step-95` Change states each figure. Revisit when the product reaches
93,000, when 0.2.0 is tagged, or when the 0.3.0 reduction lands, whichever comes first. That review
starts from the readings above. (Added to by
[DR-0050](dr-0050-budget-recheck-read-by-the-report.md). Reviewed at 0.2.0 by
[DR-0054](dr-0054-budget-review-0-2-0.md): the ceilings stay and the reviewed version is 0.2.0.
Reviewed at 0.3.0-beta.1 by [DR-0056](dr-0056-budget-review-0-3-0.md): the ceilings stay, the
recheck point moves to 94,500 for the product and 129,900 for the tests, and the reviewed version
is 0.3.0-beta.1. Reviewed again at 0.3.0-beta.1 by
[DR-0058](dr-0058-budget-recheck-0-3-0-beta-1-product.md): the ceilings stay and the product
recheck point moves to 94,750.)
