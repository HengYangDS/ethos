---
title: >-
  The preview of a Change's archive passes on a stale base and names neither the staleness nor the
  compensation a later repair will need
state: "open"
since: "v0.2.0-beta.14"
workaround: >-
  Refresh the lane's base before archiving (`ethos lane refresh-base`), answer the review the refresh
  invalidates, and archive last. The kit's `archive-all.zsh` refuses a stale base since 2026-12-12.
---

A lane's base has moved and its Change is still active. `ethos lane archive-change --change <id>
--expect-head <head> --json` (preview) answers `pass` with `state: ready_to_archive` and
`required_gaps: []`; neither the payload nor `next_action` mentions the base. The apply archives the
Change at the stale head. From then on every repair to a path of that Change is refused with
`openspec_material_path_uncovered:<path>`, whose next action is `openspec new change` — not what the
lane needs; the way back is `archive-change --compensate` (see
`archived-lane-stale-base-names-no-compensation.md`).

Measured 2026-12-11 17:44 in the lane `work/20261211-status-paradigm-report` at head
`2cf87b8d168499e145717939c73cb676e8d75e53`, under the dev runtime: `ethos lane status --json` answered
`landing_readiness.state: candidate_base_stale` and `required_gaps: [candidate_base_stale]` with
`candidate/dev` at `66d22b666`; the archive preview of the same minute answered `pass`,
`ready_to_archive`, `required_gaps: []`, `effect_state: zero_effect`. Both commands read the same lane
state.

The cost is not the stale archive itself but the repairs after it. Between 2026-12-10 12:00 and
2026-12-11 05:09 one lane issued 35 archive-related commands, of which about 19 withdrew an archive so
that a review repair or a base merge could be admitted (counted from that session's command log; not
re-run). The refresh that the land preview demands anyway (`candidate_base_stale`, with
`ethos lane refresh-base --apply`) is the same step that, done first, removes every withdrawal.

Read, not run, at the same head: the archive command's own answers
(`src/ethos/application/...`/`adapters/mutation/...` for `archive-change`) compute `residue_state` and
`compensation_state` but no base comparison, so the preview cannot name what it does not read.
