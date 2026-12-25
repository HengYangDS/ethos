---
subject: ethos:decision:test-budget-step-135
role: decision
state: canonical
decision_id: DR-0057
decision_status: accepted
date: 2026-12-26
relations:
  current_owner: ../../openspec/specs/quality/spec.md
  updates: DR-0045
---

# DR-0057: The Test Ceiling Moves to 135,000 Because Removal Cannot Make the Room

Purpose: preserve the review DR-0045 asked for, what was read for removal first, why the test
ceiling moved one more 5,000 step, and when to look again.

See also: [DR-0010: Source-budget non-compensation](dr-0010-source-budget-non-compensation.md),
[DR-0019: The source budget counts code, not layout](dr-0019-layout-invariant-source-budget.md),
[DR-0045: The test ceiling moves to 130,000 because removal cannot make the
room](dr-0045-test-budget-step-130.md), whose step and whose revisit point this record replaces,
and the `test-budget-step-135` OpenSpec Change.

## Context

DR-0045 left its revisit point at when the tests reach 128,000, when 0.2.0 is tagged, or when the
0.3.0 reduction lands. DR-0054 answered the 0.2.0 tag on 2026-12-23 at `4521849e0` with 1,887
free, and DR-0056, in the lane `docs-contract-closeout`, reviewed the 0.3.0-beta.1 recheck and
said that a Change needing more test room than the free space brings its own review under
DR-0010 with a measured removal first, and a 5,000 step only where removal truly cannot make the
room.

On 2026-12-25 the source-budget measure read 129,824 of 130,000 at `d9004796f`, the head of
`dev`, with 176 free; product 94,017 of 95,000 and tools 8,831 of 10,000.

The same day the lane `lane-operations`, which adds the `ethos lane lease revoke` verb and makes
an absorbed-ref retirement revoke an expired Lease row, read 130,248 at `4cb43cdf6`: its tests
add 3,092 tokens, 424 line-equivalents, and the lane is 248 over the ceiling. It is ready to land
otherwise: its incremental precheck passed on its archived tree (drlo-pc13-arc, 55 of 580 test
files, 678 passed, 0 findings), its model review chain covers it from `d9004796f` to `c7c9316a8`,
and its Change is archived. Its full proof stopped on the ceiling alone (`drlo`, 2026-12-26
00:11:49, verdict block gapped, root cause source-budget; the six gates that failed after it are
`gate_dependency_not_proven` downstream of it).

DR-0010 allows one 5,000 step only after the growing owner retires proved duplication and
superseded mechanics. The owner asked on 2026-11-26 for redundant code and parallel
implementations to be removed before any step, allowing one only where removal cannot make the
room, and delegated on 2026-11-25 that a measured batch which does not fit takes that order
without coming back to him.

## Decision

- **The growing owner's own redundancy.** A fresh read-only reading on 2026-12-25 of the tests
  that `lane-operations` adds at `4cb43cdf6` relative to `d9004796f` found about 350 to 400
  tokens, about 50 line-equivalents, removable without losing added-line coverage: folding the
  preview `next_action` test into the first test (about 70 tokens), one helper for the repeated
  expired-lease setup (about 90), dropping one of two coordinate rows that reach the same
  condition (14), one duplicate lease-state assertion (12), repeated "deletes nothing" probes
  (about 40), and returning the relocated legacy-role test to the shared helper it used before
  the move (about 62). The authorization continuation test, 108 tokens, covers a branch moved
  out of `absorbed.py` and could go without losing an added line.
- **The rest of the added tests.** Every other test covers a distinct branch of the new revoke
  verb or of absorbed-ref lease revocation: the store-unavailable and uncertain-commit tests each
  reach their own `except` branch, and the refusal tests each name a distinct gap. Cutting the
  1,804 tokens, 58 percent of the added tests, that the ceiling asks for would drop those
  branches.
- **Why removal does not make the room.** Counted whole, the fresh reading returns about 400
  tokens (about 50 line-equivalents) against the 1,804 tokens (248 line-equivalents) needed, and
  the lane is archived at `4cb43cdf6`, so a cut after its archive would be unowned work. The
  cleanup of the whole suite that the owner asked for on 2026-11-26 has no lane and no proved
  candidate today.
- **The step.** The test ceiling moves one step, from 130,000 to 135,000 line-equivalents.

## Alternatives Rejected

- **Hold `lane-operations` until a cleanup of the whole suite makes the room:** the reading
  returns less than the need, and the cleanup of 2026-11-26 has no lane and no proved yield.
- **Take the step inside `lane-operations`:** it would put the budget decision in a Change about
  lease revocation, as DR-0028 found with a row.
- **Compress or relabel tests:** invalid repairs under the product design contract and DR-0019.
- **A product or tools step:** the product has 656 free and tools 1,169 at the lane head, and the
  product review the 93,000 recheck point asks for is DR-0056 in `docs-contract-closeout`; this
  record moves the test ceiling alone.
- **Two steps at once:** DR-0010 allows one reviewed step at a time.

## Consequences and Boundary

- The ceiling leaves 4,752 free at the lane head and 5,176 free at `dev`, against the 424 the
  lane adds.
- The step makes room without making the suite smaller. The cleanup the owner asked for on
  2026-11-26 stays open; the next review starts from the readings in this record.
- This record admits no growth by itself. Each later step needs its own review and a measured
  removal.
- Of DR-0045, this record replaces the step and the revisit point. Its review, its rejected
  alternatives and its other consequences stand as written.

## Evidence and Revisit

The session that builds the product decided the step on 2026-12-26 under the owner's delegation
of 2026-11-25 and the order of 2026-11-26. Measurements: the source-budget readings of
2026-12-25 at `d9004796f` and `4cb43cdf6`; the per-file token counts of the lane's test diff; the
fresh read-only reading of the lane's added tests; and the proof result `drlo`. The design of
the `test-budget-step-135` Change states each figure. Revisit when the tests reach 133,000, when
0.3.0 is tagged, or when the 0.3.0 reduction lands, whichever comes first. That review starts
from the readings above and from the cleanup's own results.
