# Tasks

## 1. Superseded payload-equal commits in a non-ancestral range

- [ ] 1.1 Add the payload-identity computation and the superseded set for a non-ancestral
      range without a repair receipt in `src/ethos/adapters/repo/commit/integration.py`. Done
      when a rewritten range admits payload-equal commits and still refuses a corrected one.
- [ ] 1.2 In `_validate_commit_revisions`, keep only signature policy and trust gaps for a
      superseded revision. Done when a superseded commit with an old subject passes and an
      unsigned superseded commit still fails.
- [ ] 1.3 Add tests: a rewritten non-ancestral range with conserved payloads passes; a
      corrected commit and a new commit are judged; an unreadable remote head keeps
      `commit_range_remote_unreadable`; a tag target follows the same rule. Done when the
      tests pass.

## 2. Hosted CI fetches the missing remote head

- [ ] 2.1 Add the fetch step to `.config/ci/pipeline.cue` and render `.github/workflows/ci.yml`
      and `.gitlab-ci.yml`. Done when the rendered files match the templates and the
      projection tests pass.

## 3. Spec delta and checks

- [ ] 3.1 Place the spec delta from 契约文档 under
      `openspec/changes/commit-range-superseded-history/specs/repository-governance/spec.md`.
      Done when `openspec validate --strict` passes.
- [ ] 3.2 Pass the full precheck at the committed head. Done when the precheck passes with no
      finding.

## Workflow follow-up

- Archive, prove, publish, land and retire with the lane that carries this Change.
