## Context

See `proposal.md` — Why. What the approach turns on:

- `.config/ci/pipeline.cue` composes both Forge projections; `.gitlab-ci.yml` is generated from it
  and is not editable source. The five GitLab jobs' availability per event comes from three rule
  lists (`commitScopedRules`, `conformanceRules`, `fullSetRules`) and from `ethos:commit-policy`'s
  own list.
- The 50 most recent GitLab pipelines, read on 2026-12-11: 27 on `dev`, 18 on `main`, 6 on
  `proposal/*`, none on `merge_request_event`.
- **Correction (2026-12-11, review finding 1).** That absence is history, not configuration:
  `workflow.rules[0]` and `ethos:commit-policy`'s two `merge_request_event` rules enable
  merge-request pipelines, and when one exists it is the merge request's head pipeline. The job this
  Change added does not run there; `gitlab-aggregate-merge-requests` extends its rule to cover it.
  The paragraph below is kept as the record of what this Change decided, corrected here.
- GitLab exposes no per-job result to a dependent job. Its only native dependency lever is `needs`:
  non-optional fails pipeline creation when the job is absent, `optional: true` ignores absence.

## Goals / Non-Goals

**Goals**

- Make a missing job on a branch push impossible to mistake for a green pipeline.
- One place to change: the CUE source, with the projection still the only written projection.

**Non-Goals**

- Asserting the job set of a `main` push, of a batch head or of the drift schedule. Those are
  release and observation pipelines, not merge gates; their sets differ per event and are left to
  the pipeline's own result.
- Reading another job's result. GitLab cannot do it natively; a controller that queries the API
  would be a second authority over a fact the pipeline already knows.
- Rewriting the five jobs' rules to be derived from one table. That changes what runs on `main`,
  on a batch head and on the schedule — more than the gap needs.

## Decisions

### Assert by non-optional `needs`, on the branch-push pipeline

`needs: [job]` asserts the job exists in this pipeline and fails pipeline creation otherwise;
`needs: [{job: …, optional: true}]` asserts nothing about it. A script that queries the pipeline's
jobs through the API would need a controller, a token scope and a rate budget inside the job whose
absence it is trying to detect. Non-optional `needs` is chosen.

### One aggregate, on a push to a branch other than `main`

The job set that holds on every such push, without exception, is `ethos:commit-policy` (its `push`
rule), `ethos:host-conformance` and `ethos:npm` (the last `commitScopedRules` entry). That pipeline
gates a merge request only while no merge-request pipeline exists; the configuration does enable
one, and when it exists it is the merge request's head pipeline — see the correction below and
`gitlab-aggregate-merge-requests`.

| Event | commit-policy | host-conformance | npm | verify | external-links |
| --- | --- | --- | --- | --- | --- |
| push to `dev` or `proposal/*` | runs | runs | runs | never | never |
| push to `main`, tree differs from `dev` | runs | runs | runs | runs | runs |
| push to `main`, tree of `dev` | runs | never | never | never | never |
| `merge_request_event` | runs | runs | runs | runs | runs |
| batch head (`web`/`api` on a proposal ref) | never | runs | runs | runs | runs |
| schedule | never | runs | runs | runs | runs |

`main` is excluded because its set varies with the tree, and a branch outside the workflow's
rules (such as `work/*`) gets no pipeline at all, so the job's rule is a superset of the pushes
GitLab acts on. `ethos:external-links` is excluded because
it is `allow_failure: true` and observes sites the repository does not own — the same reason
GitHub's aggregate does not need it.

### The script asserts nothing

Pipeline creation has already proved presence. The script names the three jobs in the log and exits
zero, so no later edit can weaken an assertion by changing a comparison.

```
echo "hosted checks: ethos:commit-policy, ethos:host-conformance, ethos:npm are present in this pipeline"
```

### A `merge_request_event` pipeline would not hold the aggregate

None is created today. If the project starts creating them, the aggregate's rule needs a second
clause; the table above is where that starts.

**Correction (2026-12-11, review finding 1).** The premise was wrong: merge-request pipelines are
already enabled by the configuration, not merely unused. `gitlab-aggregate-merge-requests` adds the
second clause and the test that resolves each needed job's rules for a merge request.

## Risks / Trade-offs

- **[Pipeline creation failure is a hard, global failure]** → It fires only when a rule edit drops
  one of the three from every branch push, which is exactly the drift this closes. Repair is one
  CUE edit; pipeline creation failure blocks no push.
- **[The aggregate mirrors the rule lists by hand]** → The mirror is checked by the failure itself
  and by the projection tests; a structural derivation was rejected as a larger change.
- **[Cost]** → One extra job per non-main push on the shared image, timeout 5 minutes, in practice
  seconds.
- **[Unproved until it runs]** → No hosted GitLab pipeline has yet run with this job. Its first
  appearance is the next non-main push after landing; nothing here claims a green GitLab run.
- **[R14 / the freeze]** → This adds no gate to any tree and no requirement to the proof. It
  refuses only a pipeline that already violates an existing requirement and previously reported
  green. A tree that passes its gates today still passes them.

## Migration Plan

1. Edit the CUE, project `.gitlab-ci.yml` through `ethos lane project`, and land both in one lane.
2. Rollback: delete the job from the CUE and re-project. The next branch push then runs exactly the
   five jobs it ran before.
3. No forge setting changes; nothing to restore outside the repository.

## Surveyed before writing the test

`tool-survey "CI job graph assertion"` (2026-12-11) listed the deployed Skills, the Skills library
and market, agent-native CLIs and installed tool directories. `ci-fixer` diagnoses failing CI and
`ci-cd-and-automation` sets up pipelines; neither asserts a projected job graph. Nothing covers a
test over this repository's own projection, so the assertion is written here, beside the existing
CI projection tests.

## Open Questions

None.
