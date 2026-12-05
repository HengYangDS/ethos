# Design

## Context

Canonical `openspec/specs` holds capability directories only. A repository whose specs root also
holds a file is refused with `openspec_specs_root_entry_unexpected:<name>` at prewrite and at
readiness, and nothing in the product admits the removal: the one repair the admissibility judge
recognized (`supporting_file_relocation`, `src/ethos/adapters/openspec/lifecycle/root_repair.py`)
accepted only a Markdown file moved out of canonical specs to another tracked path. Symphron at
4c9be31 carries `openspec/specs/.gitkeep` and cannot take any tracked edit until it goes.

## Goals / Non-Goals

Goals: one exact, evidence-bound repair for an empty placeholder at the specs root, so that a
repository in that state can take its first change; no widening of what else a patch may do under
the same name.

Non-Goals: moving or deleting any other root member; a general policy waiver; the placement of a
placeholder in a governed repository (the gap itself stays).

## Decisions

1. **Recognize the removal, not the member's name.** The recognizer accepts the deletion of one
   regular, empty, non-symlink file directly under `openspec/specs`, and only while the accepted
   gap names exactly that member. A `.gitkeep` that holds content, a directory, a symlink, or a
   deletion of anything else derives no repair, and the gap stays.
2. **Keep one entry point and two exact recognizers.** `supporting_file_relocation` dispatches to
   the existing template relocation and to the placeholder removal; the caller, its evidence keys
   and the accounting of remaining gaps stay unchanged, so a consumer that reads the repair sees
   one form.
3. **Report the repaired and the remaining gaps separately.** `removed_gaps` names the one member
   the patch repairs; `remaining_shape_gaps` carries every other gap the specs root still has, so a
   patch that repairs one member cannot appear to have repaired the root.

## Risks / Trade-offs

- The repair works only for a zero-byte regular file; a placeholder with a comment line is refused.
  That is the intended boundary: an empty marker is machinery, content is material.
- A repository that keeps its `.gitkeep` elsewhere under `openspec/specs` still reports its own gap
  and is not repaired by this change.

## Migration Plan

None for ETHOS. Symphron's lane removes its `.gitkeep` with this repair once this Change lands.

## Open Questions

None.
