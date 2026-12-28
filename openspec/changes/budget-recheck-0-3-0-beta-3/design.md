# Design

## Context

See proposal.md. Under DR-0050 the source-budget declaration owns the recheck point and the
reviewed version; the report lists each reached point and a differing tracked `VERSION` in
`advisory_gaps` without changing its verdict. DR-0058 set `reviewed_version` to `0.3.0-beta.1`,
`recheck` to `{ python_product = 94750, python_tests = 133000 }` and the ceilings to 95,000,
135,000 and 10,000.

## Goals / Non-Goals

Goals: answer the due version line, bring `reviewed_version` along, and state the room the G-20
quality Changes have.

Non-Goals: no ceiling move, no recheck point move, no code or gate change, no new refusal.

## Decisions

- **The ceilings and recheck points stay.** The product stays at 95,000, the tests at 135,000
  and the tools at 10,000 line-equivalents; the points stay at 94,750 product and 133,000
  tests. DR-0054's version-triggered review kept its point the same way; a point moves only
  when a reading reaches it, and neither is reached here.
- **The reviewed version moves to 0.3.0-beta.3.** `VERSION` has moved from 0.3.0-beta.1 through
  the 0.3.0-beta.2 and 0.3.0-beta.3 tags; the report stops listing the version line until the
  next tracked `VERSION` bump.
- **The room the G-20 Changes have.** At `dev` `ecb37f203` the product has 420 free
  line-equivalents, the tests 4,323 and the tools 1,169. The tests room covers the tests
  estimate of `quality-gate-tightening` (393 free lines at the 12-24 reading); the product room
  does not cover its product estimate (1,020 free lines). A Change that needs more product room
  brings its own review under DR-0010 with a measured removal first, or cuts scope; a 5,000
  step only where removal truly cannot make the room.

## Risks / Trade-offs

- [The product at 420 free may block an early quality Change] -> the review path under DR-0010
  and the scope cut are named in the record; no step is taken before a measured removal.

## Migration Plan

The value lands with the lane that carries this Change. A revert restores `0.3.0-beta.1`.
