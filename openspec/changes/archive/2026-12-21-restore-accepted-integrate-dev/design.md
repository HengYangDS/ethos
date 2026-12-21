# Design

## Context

See the [proposal](proposal.md). Merge request !16 proposes `proposal/20261220-restore-accepted-ref`
(head `1e37901c5`, a merge of the lane head and the candidate at `10b752edb`) for `dev`. `dev`
advanced to `2dca279f2` and archived the `git-signal-outcome` and `screen-surface-ethos` Changes.
Both sides append to `CHANGELOG.md` under `[Unreleased]` and to the tail of
`openspec/specs/repository-governance/spec.md`; the additions are disjoint, so the merged content
is the union.

## Goals / Non-Goals

Goals:

- One merge commit whose parents are `1e37901c5` and `2dca279f2` that keeps every hunk from both
  sides in the two conflicted files.
- One active Change that owns the reconciliation while it is authored, archived in the same
  proposal.

Non-Goals:

- Changing product code, tests, requirements, or either side's wording.
- Rewriting the proposal history or the accepted-ref restoration records.

## Decisions

1. Record a separate integration Change instead of reusing an existing one. The proposal's five
   `restore-accepted-*` Changes are archived and `resolve_change_selection` finds no active Change
   owned by this lane (`1e37901c5` is the lane's creation boundary), so the merge admission reported
   `openspec_active_change_ambiguous` over the 49 active drafts. Those drafts are unrelated to this
   merge; authoring the reconciliation under one of them would misattribute the work.
2. Use the native merge continuation (`refresh-base --strategy merge`) instead of a rebase. The
   rebase replay conflicts on the archived spec delta in the same file, and refresh-base refuses
   every replay conflict; the merge continuation admits the resolution delta alone.
3. Keep both sides in each conflicted file without reordering either side's existing entries: in
   `CHANGELOG.md` add the candidate's `### Changed` block and its `### Fixed` entry beside the
   proposal's `### Fixed` entries; in `spec.md` place the requirement for a signalled Git ahead of
   the requirement for a recorded accepted restore, appending at the same tail.

## Risks / Trade-offs

- The proposal now carries one archived integration record in `openspec/changes/archive/`. Git
  history keeps it; the cost of the record is one small directory and one commit.
- Archiving the Change on top of the merge adds one non-merge commit to the proposal; the MR diff
  against `dev` gains that directory and nothing else.
