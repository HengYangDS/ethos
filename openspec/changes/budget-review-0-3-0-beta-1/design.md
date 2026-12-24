# Design

## Context

See proposal.md. Under DR-0050 the source-budget declaration owns the recheck point and the
reviewed version; the report lists each reached point and a differing tracked `VERSION` in
`advisory_gaps` without changing its verdict.

## Goals / Non-Goals

Goals: answer the reached product recheck point, move the reviewed version and the recheck points
to the next ones, and state how the tests' remaining 393 line-equivalents are handled.

Non-Goals: no ceiling move, no code or gate change, no new refusal.

## Decisions

- **The ceilings stay.** At the head about to land the product fits with 1,020 free; DR-0010
  allows a step only after a measured removal, and T-22 names the cleanup first.
- **The next points sit inside the remaining room.** The product point moves to 94,500 (500
  free) and a tests point is declared at 129,900 (100 free). The old product point is reached at
  the landing head and would keep the report due on every reading after it.
- **The tests stay at their ceiling.** With 393 free at the landing head, a Change that needs
  more brings its own review under DR-0010 with a measured removal first.

## Risks / Trade-offs

- [A point set close to the ceiling fires soon] -> that is its purpose: the report warns before
  the ceiling stops a lane.
- [Tests at 393 free may block an ordinary Change] -> the review path under DR-0010 is named in
  the record; no step is taken before a measured removal.

## Migration Plan

The values land with the lane that carries this Change. A revert restores the 0.2.0 values.
