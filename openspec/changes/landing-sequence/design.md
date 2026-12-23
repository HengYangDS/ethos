# Design

## Context

See [proposal.md](proposal.md) for why the landing sequence is proposed. The six gaps were read
again on `1fd02eb62` on 2026-12-23, after 0.2.0, and all six still hold.

| Gap                           | What ETHOS does today                                            | Owner                             |
| ----------------------------- | ---------------------------------------------------------------- | --------------------------------- |
| The order                     | `ethos land` ends by naming `ethos publish`, and no peer or wait | this Change                       |
| Opening a pull request        | no command creates one                                           | `forge-command`, as one more leaf |
| The admission verdict         | a job that no runner took is read as a failed one                | `hosted-unacquired-jobs`          |
| The host ticket of a pipeline | publication takes no host place                                  | `guest-pipeline-admission`        |
| `main` after `dev`            | GitHub's rule on `main` asks for the check; GitLab asks nothing  | this Change                       |
| Where a lane's evidence goes  | ignored files are deleted with the lane, and no command says so  | this Change, as guidance          |

`release-copies-run` owns none of the six.

## Goals / Non-Goals

**Goals:**

- One record of the six gaps, each with what ETHOS owns today and what the relay's scripts add.
- A design that decides each gap before any code Change takes it.

**Non-Goals:**

- No product code, no test, no specification delta in this Change.
- The proxy session's scripts stay the executor; this Change does not ask it to stop.

## Decisions

- **One continuation carries a landed head through its peers.** It runs detached, records the result
  of each step and resumes at the first step without one. Basis: on 2026-12-23 a proof passed at
  13:51 and nobody ran the next step before another lane landed at 14:47, so the lane had to
  refresh and prove again. Alternative: a longer next action for a person or an agent to run,
  which is the step that was missed.
- **A job that no runner took is no failure.** `hosted-unacquired-jobs` builds this first: it is a
  defect of one reader and needs no new surface. Alternative: read only the newest run of a commit.
  Rejected, because a real failure would then hide behind an earlier pass by order alone.
- **An unacquired run is rerun, at most five times by default.** After that the answer is `unknown`
  with its reason, never `failed`. Basis: of ETHOS's 55 runs since 2026-12-20, 42 passed at the
  first attempt, 4 at the second, 2 at the fifth and 1 at the sixth. Alternative: rerun without a
  bound, which a peer without runners would keep going for ever.
- **`main` goes to a peer after the same head passed there as `dev`.** The continuation waits for
  it on both peers, so GitLab, which has no such rule, gets the same order. Alternative: a rule on
  GitLab, which each owner would have to set on the forge.
- **Publication holds one host ticket for each guest pipeline.** `guest-pipeline-admission` owns the
  hold; the continuation asks for it and adds no queue. Alternative: one ticket around both peers,
  which holds the host while GitHub's own runners work.
- **A lane's evidence is written where it outlives the lane.** The producing command names a path
  under the control root's `build/evidence/`. Alternative: a copy at retirement, which is the step
  that people forget.
- **The admission job is reporting, not a refusal.** It reads runs that ETHOS already reads
  (DR-0035). A later design that needs a refusal puts one question to the owner first.

## Risks / Trade-offs

- [The relay's reading goes stale as the product moves] → Re-read each gap against the current
  dev before the design task is ticked.
- [The six gaps overlap other drafts (`guest-pipeline-admission` owns the ticket's hold,
  `release-copies-run` and `forge-command` touch the forge reads)] → The design task names, for
  each gap, the owning Change and what this row adds around it.
