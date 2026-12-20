# Design

## Context

The `module-layout` gate refuses `from … import X as Y` when the rename hides the source name, and
refuses imports of private names. Both violations sit in the accepted-ref restore change.

## Goals / Non-Goals

- Goal: the two audited paths pass the `module-layout` gate with unchanged behavior.
- Non-goal: any change to the restore effect, its attestation or its validation.

## Decisions

- Use `RESTORE` directly in `ref_move_policy.py`; no local name clashes with it.
- Name the builder `restore_record`, matching the public vocabulary already used by
  `restore_record_coordinates` and `restore_plan`.

## Risks / Trade-offs

- The rename touches one call site and two test call sites; a missed reference fails collection.
