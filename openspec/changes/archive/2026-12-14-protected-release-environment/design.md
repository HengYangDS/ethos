# Design

## Context

See `proposal.md` - Why. Facts read 2026-12-14 18:30-18:52:

- `.config/ci/pipeline.cue` declares each hosted job as an open struct and
  `src/ethos/adapters/projections/cue.py` emits the provider value with `nativeyaml.Marshal` after
  candidate evaluation ends, so a new job field passes through the projection unchanged; the
  generated `.github/workflows/ci.yml` carries no "generated" banner but is not an editable source
  (`docs/architecture/gate-runner.md`: `ethos lane project` writes both files from the model).
- The forge state, read by API and read back the same minute: `immutable-releases` `enabled: true`;
  environment `release` with `required_reviewers` (HengYangDS, `prevent_self_review: false`,
  `can_admins_bypass: true`) and a custom branch policy admitting `main` only.
- `release-publish` is the only release job that writes (`contents: write`, `id-token: write`,
  `attestations: write`); `release-platforms` builds and `release-binary-scan` reads.

## Goals / Non-Goals

Goals: the publication job runs under the environment, so the required review binds before the
job's first step; the projection stays the only writer of the workflow.

Non-goals: protecting the build or scan jobs; changing the release kit; any adopter-facing rule.

## Decisions

1. **The environment goes on `release-publish` alone.** It is the job that creates the release and
   holds the write tokens; gating it gates the only irreversible effect. Gating the builder would
   add an approval to a job whose output stays inside the run. Alternative rejected: protecting all
   three release jobs, which buys nothing and pauses twice.
2. **The reviewer is the owner, with self-review allowed.** A protected environment with one person
   must not deadlock: the owner dispatches the run and approves its deployment. Alternative
   rejected: `prevent_self_review: true`, which no one could then approve.
3. **Branch policy `main`.** Every release run is a `workflow_dispatch` on `main` (the release class
   `attested-main` documents it); the tag is only checked out inside the job. A policy naming the
   tag ref would refuse the dispatch.
4. **The job stays in the model, not hand-written into the YAML.** The projection contract makes
   the model the owner; a hand edit would drift on the next projection.

## Risks / Trade-offs

- A failed publish run now needs a fresh approval for each redispatch → accepted; the kit's
  `after-release.zsh` already reads the run, and the owner is present at a release.
- Immutable releases cannot be edited after publication; a partially created release could not be
  repaired by deleting and recreating it → the failure path is: disable immutable releases only
  with the owner's word, repair, and enable again; the release kit's publish step creates the
  release with all assets in one command, which makes a partial release unlikely.
- `can_admins_bypass: true` lets the owner bypass the review from the API → recorded, not changed;
  the review is a human step for the human who dispatches.
- The approval now sits between the build legs' upload and its only reader. Those uploads carry
  `retention-days: 14`, while a pending environment review can stay open for up to 30 days and does
  not count against `timeout-minutes`. An approval that comes more than 14 days after the build
  leaves `download-artifact` with nothing, and the assembler refuses for a missing platform: it
  fails closed, and the run must be redispatched. Approve within 14 days of the dispatch, or
  redispatch; a release is dispatched and approved while the owner is present, which keeps this a
  bound and not a routine.
- The approval is asked for only after the build legs passed (`needs.release-platforms.result ==
  'success'` in the model's condition): the condition holds a status function, so the implicit
  `success()` is dropped, and without the clause a failed leg would still send the owner a review
  request for a publication that cannot succeed and would train the reviewer to approve red.

## Migration Plan

The settings are already on; this Change makes them bind at the next projection. Rollback is the
reverse: remove the field, project, and the environment stops applying. The settings stay until
the owner turns them off.

## Open Questions

None that change the tasks.
