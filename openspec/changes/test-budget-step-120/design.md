# Design

## Context

See the [proposal](proposal.md) and DR-0040, the record that task 1.2 of this Change writes.
DR-0028 and DR-0033 took the previous test steps the same way. The three ceilings were read on
2026-12-04 with the source-budget measure at `6b5482cfe` (dev): the product is 84,615 of 90,000,
the tests 114,388 of 115,000, and the tools 8,847 of 10,000. The two waiting lane heads were read
the same day: `rehearsal-admission` at 114,956, and `peer-accepted-history` at 114,167 against a
base of 113,850, which puts its own addition at 317. The stacked reading of 2026-12-01
(`stack-1212-with-lanes-20261201.out`) put the three proposed 12-12 rows with the three waiting
lane diffs at 115,227, 227 over.

## Goals / Non-Goals

Goals:

- One reviewed 5,000 step for the tests, with the removal that preceded it and its consumers
  recorded.

Non-Goals:

- A product or tools step. The product stands at 84,615 of 90,000 and the tools at 8,847 of
  10,000.
- The scouting sweep's removals. Its mechanical part measures about 126 lines, unproved to be
  safe to cut, and its judgement part (about 216 lines) is planned after the tag.
- The work of the lanes and rows that the space is for.

## Decisions

1. **One step of 5,000, alone and first in the order of landings.**
   - **Rests on:** DR-0010's rule of one reviewed step; DR-0028's finding on a step inside a
     row; the rehearsal lane's head reading 114,956 of 115,000 on 2026-12-04.
   - **Considered:** the step inside the rehearsal lane, whose head already sits 44 short of the
     ceiling; two steps at once.
   - **Chosen because:** a step inside a row puts the budget decision in that row and leaves the
     others without space, and the lane that lands first needs the room at its own landing.
   - **Applies to:** the test ceiling only, from 115,000 to 120,000.
2. **The removal that DR-0010 asks for precedes this Change and lands beside it.**
   - **Rests on:** the cleanup patch `ec70b6696` of 2026-11-27 (99 files of product and tests:
     redundant code and parallel implementations), landed by the owner's decision D-41 and
     shipping with 0.2.0-beta.13; the scouting sweep of 2026-12-03 at `1018883ab`.
   - **Considered:** landing the sweep's mechanical part in this Change.
   - **Chosen because:** the mechanical part is about 126 lines, a percent of the step, and its
     same-shape groups and repeated runs still need a test run to prove each cut; the judgement
     part needs the whole suite's coverage and its review is planned after the tag. The removal
     that the growing owner owed was made and landed before this record.
   - **Applies to:** the record's "removed first" section. This Change cuts no test.
3. **The necessity is stated from measured lane heads and the stacked row reading, not from
   estimates of unbuilt work.**
   - **Rests on:** 885 test line-equivalents measured on two lane heads against 612 free; the
     stacked reading of 2026-12-01 at 227 over; the forge lane's tests not yet measured.
   - **Considered:** adding an estimate of the forge lane's tests.
   - **Chosen because:** the two measured heads alone already exceed the free space, so the
     step's necessity does not rest on an estimate.
   - **Applies to:** the figure in DR-0040. It is no budget for any lane, and each lane is
     measured again when it enters.
4. **The record is DR-0040.**
   - **Rests on:** DR-0031's one-form rule; DR-0039 is held by the peer lane's record
     `docs/decisions/dr-0039-peer-accepted-history-in-a-merge.md`, authored on 2026-11-30 in
     that lane and landing with the 12-12 batch.
   - **Considered:** taking DR-0039 and renumbering the peer record at its landing.
   - **Chosen because:** a number is assigned when a record is authored; renumbering an accepted
     record in another lane would edit work this lane does not own.
   - **Applies to:** `docs/decisions/README.md` and the relations of both records.

## Risks / Trade-offs

- The space is shared: a lane that grows takes from the others. DR-0040 names the revisit point
  at 118,000.
- The step is not expected to hold 0.2.0 and beyond: the forge lane, the 12-12 rows and later
  batches follow.
- The scouting sweep's judgement part is unproved; the next review reads coverage by test.
