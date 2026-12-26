# Design

## Context

See proposal.md. Under DR-0050 the source-budget declaration owns the recheck point and the
reviewed version; the report lists each reached point and a differing tracked `VERSION` in
`advisory_gaps` without changing its verdict.

## Goals / Non-Goals

Goals: answer the reached product recheck point, move the product recheck point to the next one,
and state the room the quality Changes have.

Non-Goals: no ceiling move, no reviewed version change, no code or gate change, no new refusal.

## Decisions

- **The ceilings stay.** At `dev` `d9f3e581e` the product fits with 461 free; DR-0010 allows a
  step only after a measured removal, and the quality Changes ahead include dead-code and size
  retirement.
- **The next product point sits inside the remaining room.** The point moves to 94,750 (250
  free), about half the 461 free now; the old point is reached at `dev` and would keep the
  report due on every reading after it.
- **The tests keep their point and ceiling.** DR-0057 moved the tests ceiling to 135,000 and set
  the tests point at 133,000; the reading of 130,521 leaves 2,479 to the point.

## Risks / Trade-offs

- [A point set close to the ceiling fires soon] -> that is its purpose: the report warns before
  the ceiling stops a lane.
- [Product at 461 free may block an early quality Change] -> the review path under DR-0010 is
  named in the record; no step is taken before a measured removal.

## Migration Plan

The value lands with the lane that carries this Change. A revert restores 94,500.
