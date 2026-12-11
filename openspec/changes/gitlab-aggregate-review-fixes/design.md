## Context

The aggregate job `ethos:hosted-checks` asserts the job set of every pipeline a merge is gated on by
declaring non-optional `needs`: a needed job absent from the pipeline makes pipeline creation fail.
`tests/architecture/test_gitlab_aggregate.py` is what keeps that promise checkable before the forge
sees it. It resolves each needed job's ordered rule list for the events the aggregate runs on.

The review found that resolver wrong in two ways, both of which make it answer "the job runs" when
GitLab would leave the job out:

- It returned `True` after the loop, treating "no rule matched" as "runs". GitLab adds a job only
  when one of its rules matches, so the fallthrough asserted the opposite of the platform.
- It matched merge-request clauses by prefix. `ethos:commit-policy` has two of them: the first needs
  `$CI_MERGE_REQUEST_SOURCE_BRANCH_SHA` and `$CI_MERGE_REQUEST_TARGET_BRANCH_SHA`, which GitLab sets
  only in a merged-results pipeline; the second needs `$CI_MERGE_REQUEST_DIFF_BASE_SHA`, which the
  default detached merge-request pipeline sets. The prefix match fired on the first rule and never
  reached the second, so deleting the rule that carries the default case passed the test.

## Goals / Non-Goals

- Goal: the test fails when a needed job would stop running in any pipeline the aggregate gates,
  and fails loudly — naming the clause — when a condition changes shape.
- Goal: the archived records state what ships, with the correction visible rather than silent.
- Non-goal: changing the aggregate, the CUE source, the projection or any Forge setting.
- Non-goal: renaming the accepted requirement. A title is its identity (the 2026-11-16 resolution on
  specification governance), so a rename is not the route; the text and scenarios carry the scope.

## Decisions

### The walk follows GitLab's rule resolution, including the no-match case

First matching rule decides; a rule without `if` is the catch-all; `when: never` keeps the job out;
a list that matches nothing keeps the job out. A condition the walk does not recognize raises, so a
new guard fails the test rather than passing it. A unit case pins the no-match rule directly, which
makes the corrected fallthrough self-proving rather than an argument.

### The two merge-request flavours are separate events

A detached pipeline sets only `CI_MERGE_REQUEST_DIFF_BASE_SHA`; a merged-results pipeline sets the
source and target branch SHAs as well. Both are `merge_request_event` pipelines, both are gated on
the aggregate, and a needed job must resolve in both. The events are named
`"merge request"` and `"merge request with merged results"`, and the conditions are matched as exact
strings: an edited guard raises instead of being read as a prefix.

### The corrections live in the archived records, carried by this Change

An archived Change admits no further writes under its own name, so the corrections are carried here
and written where the wrong statement is, each with a visible correction note naming the review
finding — the form the earlier correction in the same record already uses. The alternative, a
correction recorded only here, would leave the archive stating the opposite of what ships.

### The accepted requirement is not touched

Its text already covers both events, and no scenario changes. Editing it would be a Change of its
own; there is nothing to change.

## Risks / Trade-offs

- Matching conditions as exact strings makes the test fail when an author edits a condition. That is
  the intent: the failure names the clause, and the author updates the walk with the change. The
  cost is one line per new clause form, paid when a clause form is introduced.
- The walk models GitLab's rule engine, which is a second statement of platform behavior. It is not
  a second authority for the pipeline: the source remains `.config/ci/pipeline.cue` and the test
  reads the projected YAML. If GitLab changes rule resolution, this walk must follow; the pinned
  lists and the raise make that visible rather than silent.

## Migration Plan

None. The test and the records change; the pipeline, its projection and every Forge setting stay as
they are.

## Open Questions

None.
