# Proposal

## Why

GitHub ends a job that no runner took as `cancelled`, and the run that holds it as failed. ETHOS
reads that as `hosted_run_failed`: the head is reported as broken although none of its checks was
wrong. macOS arm64 runners are scarce, so this is common: of this repository's 55 runs since
2026-12-20, 42 passed at the first attempt and 7 needed two to six. The aggregate job that waits for
the others fails with it, so the list of failed jobs names a job that is not at fault either.

## What Changes

- The hosted observation tells a job that no runner took apart as `unacquired`. GitHub states this
  itself, in the annotation of the job; the reader repeats that statement and infers nothing.
- A run that holds such a job is `unacquired` instead of `failed`: part of it never ran, so it is no
  verdict yet. The observation is then `unknown` with `hosted_run_unacquired:<peer>`, and never a
  pass.
- The registered repair of the new gap is the rerun of the failed jobs.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-governance`: a run of which no runner took a job is unacquired, not failed.

## Impact

`src/ethos/adapters/mutation/publication/hosted_runs.py`,
`src/ethos/application/publication/hosted.py`, `src/ethos/contracts/codes/gaps.toml`, their tests,
`docs/reference/command-plane.md` and `CHANGELOG.md`. A consumer of `ethos publish
--observe-hosted` meets one new state and one new gap; exit status 1 stays. ETHOS reruns nothing
here: a bounded rerun belongs to the landing sequence.
