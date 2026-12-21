# Design

## Context

See the [proposal](proposal.md). Merge request !16 proposes
`proposal/20261220-restore-accepted-ref` for `dev`. The lane head `735acb687` merged the
candidate at `2dca279f2` and archived the `restore-accepted-integrate-dev` Change. While the
full proof waited in the host queue, the candidate moved to `1d9326c15` with the archived
`redundancy-cleanup` Change, and the proof ended with `candidate_base_stale`. The candidate's six
commits touch product code, tests and its own archive; they touch none of the files the proposal
changed under `CHANGELOG.md` or `openspec/specs/repository-governance/spec.md`.

## Goals / Non-Goals

Goals:

- One merge commit whose parents are `735acb687` and `1d9326c15`.
- One active Change that owns the reconciliation while it is authored, archived in the same
  proposal.

Non-Goals:

- Changing product code, tests, requirements, or either side's wording.
- Rewriting the proposal history or the earlier integration record.

## Decisions

1. Record a second integration Change instead of reopening the archived `restore-accepted-integrate-dev`
   Change. That Change's archive describes the merge of `2dca279f2`; the new merge of `1d9326c15`
   is a separate fact and gets its own record.
2. Use the native merge continuation (`refresh-base --strategy merge`) instead of a rebase. It
   records both parents and needs no replay of the proposal's commits.

## Risks / Trade-offs

- The candidate may move again while the next full proof waits. The proof will then report
  `candidate_base_stale` again and this merge must be repeated.
- The proposal carries a second archived integration directory; Git history keeps it and the MR
  diff against `dev` gains that directory and the merge's product code from the candidate.
