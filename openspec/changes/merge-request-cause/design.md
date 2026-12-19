# Design

## Context

`ethos lane refresh-base --strategy merge` records each merge request in an Attestation, and the
merge effect compares the next request for the same merge with the record. Three sites refuse
`merge_request_stale` when they differ:

- `_preview` in `adapters/mutation/lane_lifecycle/merge.py`, which compares a prepared request with
  the one a `--mode continue` preview would build;
- `recognized_merge` in `adapters/repo/merge/effect.py`, which replays a completed merge;
- the same function for a prepared but unfinished merge.

Each comparison returns one boolean, so the refusal cannot say what differed.

## Goals / Non-Goals

**Goals:**

- The refusal names every request field that differs, so the caller can correct its request.
- One comparison owns the field difference; the three sites read it.

**Non-Goals:**

- No change to when a request is refused, and no new gap code.
- The other merge refusals (`merge_state_stale`, `merge_runtime_changed`,
  `merge_candidate_changed`) already name their cause by their code; they stay as they are.

## Decisions

- **The detail is the sorted list of differing field names.** The fields are the keys of the
  recorded request (`lease`, `candidate_ref`, `candidate`, `source_head`, `runtime`, `mode`,
  `subject`). Values stay out of the gap: a Lease or a subject is long, and a gap is a code with a
  short detail, as `openspec_active_change_ambiguous:<changes>` already is. The full request stays
  in the Attestation for anyone who needs the values.
- **A replay also names `head` and `state`.** The replay check compares the expected head and the
  expected state digest besides the request. A difference in either is named the same way, so the
  three conditions that the boolean joined are reported apart.
- **`differing_fields` lives in the merge effect.** The effect owns the recorded request's shape,
  and the lifecycle module already imports from it. `refuse_stale_request` raises nothing when no
  field differs, so each site calls it unconditionally.
- **The replay reads a recorded runtime only when it is there.** The old check read
  `request["runtime"]` unconditionally; a record without that key raised `KeyError`, which the
  lifecycle module reports as a merge failure rather than a stale request. The field comparison
  covers the missing key.

## Risks / Trade-offs

- A reader that matches the whole gap text `merge_request_stale` misses the new form. ETHOS reads
  gap codes through `gap_code`, and a repository search finds no whole-text comparison; an outside
  reader that does so would need the code before the colon, as for every other detailed gap.
