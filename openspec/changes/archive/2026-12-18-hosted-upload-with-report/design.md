# Design: upload the hosted verification report only when the job wrote one

## Context

See proposal.md — Why. The common model's GitHub verification job runs its proof step with stdout
redirected to the declared `report_path` (`... ethos prove --host --execute --full --json >
<report_path>`), then uploads `report_path` plus `evidence_paths` with
`actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9`. Its upload step carries
`if: "always()"` and `"if-no-files-found": "error"`.

## Goals / Non-Goals

- Goal: an earlier step's failure or a cancelled GitHub verification job does not add a second
  failure from the upload step when the report was never written.
- Goal: when the verification step ran and wrote its report, the upload still runs with the same
  paths and 14-day retention.
- Non-Goal: the GitLab verification jobs (`artifacts.when: always` stays) and ETHOS's own
  `.config/ci/pipeline.cue` projections; neither is part of the reported gap.

## Decisions

1. **Gate the GitHub upload step on `!cancelled() && hashFiles('<report_path>') != ''`.** GitHub
   recommends `!cancelled()` in place of `always()` for a step that runs after failure but not
   after cancellation, and `hashFiles` returns an empty string when the pattern matches no file,
   so the step runs exactly when the report exists. The expression is wrapped in `${{ }}` because
   it begins with `!`, which YAML would read as a tag. The alternative — changing only
   `if-no-files-found` to `warn` and keeping `always()` — still invokes the upload action on every
   failed or cancelled job and only silences its result.
2. **Keep `"if-no-files-found": "error"`.** With the gate the step runs only after `hashFiles`
   matched `report_path`, so the error remains a loud failure for a file that vanishes between
   the two steps; `warn` would let a missing upload pass silently.
3. **Gate on the report path, not the evidence paths.** The proof step's redirection writes
   `report_path` whenever that step runs; `evidence_paths` are optional and a partial run may not
   have produced all of them. A missing report means the verification step did not complete.
4. **Assert the generated condition in the projection test.** The regression compiles a repository
   with a non-default `report_path`, then asserts the exact `if` string with that path
   interpolated, that `if-no-files-found` is `error`, and that retention and paths are unchanged.

## Risks / Trade-offs

- `hashFiles` reads the workspace on the runner; the report path is relative to the workspace root,
  as the proof step's redirection is. Mitigation: the expression interpolates `policy.report_path`,
  the same declaration the proof step and the upload `paths` use.
- A verification step that succeeded without writing a report would now skip the upload instead of
  failing it. Mitigation: the proof step's shell redirection creates the report file when the step
  starts, so a skipped upload means the step did not run — an earlier failure or a cancelled job,
  which already fails the job.
