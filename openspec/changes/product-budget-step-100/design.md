# Design

## Context

See proposal.md. DR-0010 allows one 5,000 step only after the growing owner retires proved
duplication and superseded mechanics. DR-0047 took the product ceiling from 90,000 to 95,000 on
2026-12-17 after a scan of `src/ethos` and a fresh read-only pass over the waiting lane's diff;
DR-0056, DR-0058 and DR-0059 kept the ceiling. 统筹规划 decided on 2026-12-28 that
`quality-gate-tightening` 2.2 lands in full scope: measure first, delete accidental complexity
in the scope if any, otherwise take one step.

## Goals / Non-Goals

Goals: measure the budget at `dev` `80df1fc9c`, read the A2–A8 scope for removable accidental
complexity, and take the one 5,000 step with the recheck point and rationale DR-0010 asks for.

Non-Goals: no tests or tools ceiling move, no scope cut, no code or gate change, no new
refusal, no other G-20 Change reviewed here.

## Decisions

- **The readings.** At `dev` `80df1fc9c` the source-budget gate reports: verdict pass, state
  clean, no required gaps; enforced product 94,580 of 95,000 (420 free), tests 130,677 of
  135,000 (4,323 free), tools 8,831 of 10,000 (1,169 free); `advisory_gaps` [].
- **The removal read.** A read-only scan of `src/ethos` at `80df1fc9c` parsed 4,006 top-level
  definitions and found no definition named nowhere else (the 29 names not matched in
  `src/ethos` are provider entry points named by dotted path in `system/*.toml` or public
  functions used by `tests/` and `tools/`) and no two function bodies of three or more
  statements identical. The scope A2–A8 touch (the gate declarations, the gate adapters and
  the proof wiring) holds no removable accidental complexity that makes the room; the 420
  free do not cover the estimated 1,020.
- **The step.** The product ceiling moves one 5,000 step, from 95,000 to 100,000
  line-equivalents; the tests ceiling 135,000 and the tools ceiling 10,000 stay.
- **The recheck point.** `recheck.python_product` moves from 94,750 to 97,300 (2,700 free
  under the new ceiling, about half the 5,420 free the reading leaves after the step, as
  DR-0056 and DR-0058 set their points at about half the room). `recheck.python_tests` stays
  133,000. `reviewed_version` stays 0.3.0-beta.3.
- **What this admits.** Room for `quality-gate-tightening` 2.2 in full scope (1,020
  estimated, 4,400 free after it); each later G-20 Change repeats this review.

## Risks / Trade-offs

- [The step admits growth without a measured removal] -> the step is one 5,000 and the next
  review is due at 97,300; each later Change brings its own review.
- [The 1,020 estimate may be off] -> the reading after 2.2 is the next review's starting point.

## Migration Plan

The two values land with the lane that carries this Change. A revert restores 95,000 and
94,750.
