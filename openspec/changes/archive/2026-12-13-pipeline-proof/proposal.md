# Proposal

## Why

Nine governed repositories run ETHOS's full proof in CI through the common verification model, and
five run none: aigw-cli, architecture-publisher, openai-responses-proxy, web-ingestion-benchmark
and symphron. Nothing in ETHOS tells them, so the obligations the paradigm reports reach those five
only when a session happens to run ETHOS by hand. The owner set the order on 2026-12-10: every
governed repository gets an enforcement point that runs ETHOS before the end-state rule is built
on top of it (D-104, step 2).

## What Changes

- The audit reports, as a reporting obligation `pipeline-proof`, each Forge a repository runs CI on
  where no job runs ETHOS's full proof, and a repository that runs CI on no Forge. The verdict does
  not change.
- The paradigm declares, once, the command form that counts as ETHOS's full proof. A GitLab job
  counts with the `script` it inherits through `extends`.
- The repair names the common verification model, `.config/ci/verification.cue`, through
  `ethos lane project`; no repair writes a pipeline.
- Not in this Change: reading a job's trigger, `include:` files and `!reference` tags, failures a
  job allows, and a proof behind a task runner; these are the conditions for arming, which the
  release law dates. ETHOS's own CI, which runs its proof through a task-runner session, is
  reported like any other until it changes after 0.2.0.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `repository-paradigm`: four added requirements, "A governed repository proves its CI with ETHOS",
  "Only a job's own full proof counts", "A proof step counts only when written in plain words" and
  "A GitLab job runs the script it inherits".

## Impact

The paradigm declaration (`src/ethos/contracts/paradigm/`), the paradigm's report and a new reader
beside the pipeline-model reader (`src/ethos/repository/paradigm/`), the conforming fixture, the
common verification model's test, and the changelog. No verdict, required gap or repair plan of a
conforming repository changes on the day of shipping (DR-0035: a reporting rule is not a new rule
of the freeze). Each repository sees the gap after it moves to the release that carries the
reader.
