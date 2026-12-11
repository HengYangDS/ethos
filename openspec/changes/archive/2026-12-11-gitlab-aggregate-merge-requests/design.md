## Context

See `proposal.md` — Why. The aggregate's current rule matches a push to any branch other than
`main`; `workflow.rules[0]` and `ethos:commit-policy`'s two `merge_request_event` rules configure
merge-request pipelines, and none has run yet. A merge request's check reads its own pipeline when
one exists.

## Goals / Non-Goals

**Goals**

- One aggregate name on every pipeline a merge is gated on: a non-main push and a merge request.
- A test that fails if a needed job stops resolving to run for a merge request, not just if a
  clause disappears.

**Non-Goals**

- Asserting the `main` push or the drift schedule, as before: different sets, not merge gates.
- Changing `ethos:commit-policy`'s merge-request rules or any other job's rules.

## Decisions

### Extend the one job rather than add a second

The three needed jobs exist in a merge-request pipeline exactly as on a non-main push, so one rule
with two alternatives and one `needs` list covers both. A second job would duplicate the contract
and could drift from it.

### `artifacts: false` on every need

`ethos:host-conformance` publishes two evidence files. The aggregate reads neither, and the previous
Change's design says so; GitLab's default is to fetch them. The projection now states it.

### A reachability test, not a presence test

The previous test proved a matching clause existed somewhere in the list. A clause inserted before
the catch-all could shadow it and still pass. The test now walks each needed job's ordered rules for
a merge request and a non-main push and requires the job to resolve to run.

### What can still fail pipeline creation, and why that is acceptable

On a merge-request pipeline `ethos:commit-policy` exists by its `$CI_MERGE_REQUEST_DIFF_BASE_SHA`
rule, which GitLab sets for every merge-request pipeline. If that rule were removed, pipeline
creation would fail — the same class of loud failure the aggregate exists to produce, now covering
the pipeline a merge actually reads.

## Risks / Trade-offs

- **[An aggregate on merge-request pipelines costs one job per merge request]** → It runs `echo`
  and waits on three jobs the pipeline already runs; no artifact download after this Change.
- **[The archived Change's text is corrected after its archive]** → Recorded as a correction in
  that Change's design, not rewritten silently; this Change carries the behaviour.

## Migration Plan

1. Edit the CUE, project `.gitlab-ci.yml`, land both.
2. Rollback: remove the merge-request alternative and the `artifacts: false` entries; re-project.

## Open Questions

None.
