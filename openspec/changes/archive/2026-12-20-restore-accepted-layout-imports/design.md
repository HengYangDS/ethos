# Design

## Context

The `module-layout` gate refuses `from … import X as Y` when the rename hides the source name, and
refuses imports of private names. Both violations sit in the accepted-ref restore change. The
decision-density check separately measures `applied_restore` and `accepted_provenance_heads` at
16, above its threshold of 15.

## Goals / Non-Goals

- Goal: the audited paths pass the `module-layout` gate and the decision-density check with
  unchanged behavior.
- Non-goal: any change to the restore effect, its attestation or its validation.

## Decisions

- Use `RESTORE` directly in `ref_move_policy.py`; no local name clashes with it.
- Name the builder `restore_record`, matching the public vocabulary already used by
  `restore_record_coordinates` and `restore_plan`.
- Move the effect lookup and the worktree-pending check out of `applied_restore` as
  `_plan_effects` and `_worktrees_pending`, and the head-collection loop out of
  `accepted_provenance_heads` as `_candidate_accepted_heads`. Each helper holds one step of the
  existing logic; the baseline file is not raised and no existing pinned entry changes.

## Risks / Trade-offs

- The rename touches one call site and two test call sites; a missed reference fails collection.
