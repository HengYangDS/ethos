# Proposal

## Why

The 0.2.0 gate reads 10 rows in the gate on 2026-12-18 at `dev` = `f60902482`, against the line of
6 for 2026-12-19 and 0 for the freeze on 2026-12-26. Two of the ten are active Changes with tasks.
The other eight have no claimant and no Change with tasks: four landed first slices whose
remainder has no Change with tasks, one drafted Change with a proposal only, and three rows with
no Change at all. Left in the gate, the seven the slip order does not name can only wait for the
owner, and the freeze would be a date the reading cannot meet.

## What Changes

- DR-0048 records the owner's decision of 2026-12-18 00:06:12 (「按照推荐的方式」, owner words D-178)
  to move the eight unclaimed rows out of the 0.2.0 gate for 0.2.1's first batch: `fast-tier`,
  `gate-environment`, `rollback-after-repair`, `gate-reuse`, `lane-operations`,
  `release-provenance`, `reference-workstation` and `stable-release-path`, each with its ground
  and what 0.2.0 lacks without it.
- Two rows stay: `store-retention` (17/18) and `proof-output-scratch` (14/18), each an active
  Change with tasks.
- `fast-tier`, `release-provenance` and `reference-workstation`, which DR-0029's protection
  sentence can be read to cover, leave by the owner's recorded decision and not by the slip order;
  DR-0029's slip rule, slip order, protection list and lines stand for every later cut.
- The freeze stays 2026-12-26 and no date is written.

Not breaking: the gate's row list is read by this repository's own release process, and no
governed repository pins it.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None. The gate's row list is owned by the decisions in `docs/decisions`, not by a specification,
so `skip_specs: true` applies.

## Impact

`docs/decisions/dr-0048-gate-keeps-the-rows-under-work.md`, `docs/decisions/README.md`, DR-0029's
front matter and its slip-rule paragraph, and this Change.
