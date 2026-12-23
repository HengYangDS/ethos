# Design

## Context

See [the proposal](proposal.md). `hosted_runs.py` reads one listing of a commit's runs and, for a
run that failed or still runs, its jobs. This is the first slice of the decisions in
[the landing sequence](../landing-sequence/design.md).

Read from GitHub on 2026-12-23: a job that waited 16 minutes for a macOS arm64 runner is
`completed` and `cancelled` and has no step and no runner. Its annotation says "The job was not
acquired by Runner of type hosted even after multiple attempts". The aggregate job of the same run
ran, and failed because the job that it needs did not succeed.

## Goals / Non-Goals

**Goals:**

- A head whose jobs could not start is not reported as a head whose checks failed.
- No fact is inferred: the provider's own statement decides.

**Non-Goals:**

- Rerunning a job, waiting for a run or counting attempts.
- GitLab. Its jobs run on this repository's own runners, and none has ended this way.
- The release rehearsal's reader. Its verdict is one job, and a person dispatches the rehearsal.

## Decisions

- **The annotation decides, not the shape of the job.** A job that was cancelled before it started
  looks the same when a person cancelled it or a failed sibling of its matrix did. Only the
  annotation says that no runner took it. It costs one more read for each cancelled job without a
  step, in a run that already failed. Alternative: read `cancelled` without steps as unacquired.
  Rejected, because a matrix that fails fast would then hide its real failure.
- **An unread or reworded annotation leaves the job failed.** That is the state of today, and it
  is the strict one.
- **One unacquired job makes the run unacquired, whatever else failed in it.** The aggregate job
  always fails too, and GitHub's listing does not say which jobs it needs. Alternative: read the
  dependencies from the workflow file at that commit. Rejected: names that hold an expression
  would have to be matched, to save one rerun in the rare run that also holds a real failure. That
  failure stays listed as `failed`, and the rerun shows it alone.
- **A passed run of the same commit does not answer for it.** One workflow can run different jobs
  for different refs, as this repository's does for `main`, so a pass there would hide jobs that
  never ran for `dev`.
- **The verdict is `unknown`.** An unacquired run comes before a running one in the order that
  decides, because it needs a step and a running one needs only time.

## Risks / Trade-offs

- [GitHub rewords the annotation] → The run reads as failed again, as it does today; the test
  holds the wording of 2026-12-23.
- [A real failure beside an unacquired job reads as `unknown`] → Its job is listed as `failed`,
  and no landing or publication reads this state as a pass.
